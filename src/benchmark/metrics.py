import math
import statistics


def percentile(values, q):
    if not values:
        return None
    values = sorted(values)
    position = (len(values) - 1) * q
    lo, hi = math.floor(position), math.ceil(position)
    return values[lo] + (values[hi] - values[lo]) * (position - lo)


def aggregate(rows):
    successes = [r for r in rows if not r.get("error")]
    result = {"attempts": len(rows), "successes": len(successes),
              "error_rate": sum(bool(r.get("error")) for r in rows) / len(rows) if rows else None,
              "timeout_rate": sum(r.get("error") == "timeout" for r in rows) / len(rows) if rows else None}
    for field in ("ttft_s", "first_sentence_s", "latency_s", "tokens_per_second"):
        vals = [r[field] for r in successes if r.get(field) is not None]
        result[field] = {f"p{int(q*100)}": percentile(vals, q) for q in (.5, .95, .99)}
    result["usage"] = {key: sum((r.get("usage", {}).get(key) or 0) for r in rows) for key in ("input", "output", "reasoning", "cached", "cache_write")}
    result["usage_missing_attempts"] = sum(not r.get("usage_reported", False) for r in rows)
    result["cost_usd"] = sum(float(r.get("cost_usd", 0)) for r in rows)
    result["cache_utilization"] = result["usage"]["cached"] / result["usage"]["input"] if result["usage"]["input"] else None
    result["quality_status"] = "NOT RUN: requires blind human ratings"
    result["latency_uncertainty"] = "Descriptive quantiles; small samples and retry selection can bias estimates."
    return result
