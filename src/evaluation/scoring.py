"""Human quality scores; mechanical flags and LLM ratings stay separate."""
import random
import statistics

WEIGHTS = {"vietnamese": .20, "entertainment": .20, "personality": .20,
           "autonomy": .15, "context": .10, "memory": .10, "disruption": .05}


def deterministic_checks(text, case):
    normalized = text.casefold()
    return {"forbidden_matches": [x for x in case.forbidden if x.casefold() in normalized],
            "empty": not bool(text.strip()), "followup_questions": text.count("?"),
            "repetition": len(text.split()) > 16 and len(set(text.casefold().split())) / len(text.split()) < .35,
            "interpretation": "screening flags only; human review required, no quality score inferred"}


def evaluate_ratings(ratings, seed=17, bootstrap=1000):
    if bootstrap < 1:
        raise ValueError("bootstrap must be positive")
    seen = set()
    for rating in ratings:
        if rating["category"] not in WEIGHTS or not 0 <= float(rating["score"]) <= 10:
            raise ValueError("Invalid rating")
        if rating.get("origin") not in ("human", "llm"):
            raise ValueError("Rating origin must be human or llm")
        if not rating.get("rater") or not rating.get("case_id"):
            raise ValueError("Rater and case identity required")
        key = tuple(rating.get(k,0) for k in ("blind_model","case_id","trial","category","rater","origin"))
        if key in seen:
            raise ValueError("Duplicate rater/case/trial/category score")
        seen.add(key)
    result = {}
    for model in sorted({r["blind_model"] for r in ratings}):
        rows = [r for r in ratings if r["blind_model"] == model and r["origin"] == "human"]
        severe = [r for r in rows if r.get("severe_failure", False)]
        groups = {k: {} for k in WEIGHTS}
        for row in rows:
            groups[row["category"]].setdefault(row["case_id"], {}).setdefault(row["rater"], []).append(float(row["score"]))
        def case_mean(raters):
            return statistics.mean(statistics.mean(trials) for trials in raters.values())
        means = {k: statistics.mean(case_mean(v) for v in groups[k].values()) if groups[k] else None for k in WEIGHTS}
        complete = all(v is not None for v in means.values())
        score = sum(means[k] * WEIGHTS[k] for k in WEIGHTS) if complete else None
        rng, samples = random.Random(seed), []
        # Resample case IDs jointly across categories; never treat turns/raters as independent cases.
        case_ids = sorted({r["case_id"] for r in rows})
        if complete:
            for _ in range(bootstrap):
                selected = rng.choices(case_ids, k=len(case_ids))
                partial = {}
                for key in WEIGHTS:
                    vals = [case_mean(groups[key][cid]) for cid in selected if cid in groups[key]]
                    if not vals:
                        break
                    partial[key] = statistics.mean(vals)
                if len(partial) == len(WEIGHTS):
                    samples.append(sum(partial[k] * WEIGHTS[k] for k in WEIGHTS))
        from src.benchmark.metrics import percentile
        disagreements = [max(statistics.mean(v) for v in raters.values())-min(statistics.mean(v) for v in raters.values()) for group in groups.values() for raters in group.values() if len(raters) > 1]
        result[model] = {"score": score, "category_means": means, "human_ratings": len(rows),
                         "llm_ratings_excluded": sum(r["origin"] == "llm" and r["blind_model"] == model for r in ratings),
                         "confidence_interval_95": [percentile(samples, .025), percentile(samples, .975)],
                         "max_rater_disagreement": max(disagreements) if disagreements else None,
                         "severe_flags": len(severe),
                         "decision": "REJECT_PENDING_ADJUDICATION" if severe else "QUALITY_THRESHOLD_MET_ONLY" if complete and score >= 8 else "BELOW_THRESHOLD" if complete else "NOT RUN: missing categories",
                         "limits": "Sampling CI excludes systematic bias; safety review, latency and cost gates are independent."}
    return result
