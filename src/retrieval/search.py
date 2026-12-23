"""Simple lexical and cosine fusion. Eligibility is applied before reaching this module."""
import re

from src.cognitive.memory import meaningful_words

LIMITS = {'memory': 4, 'culture': 2, 'character': 1}
FLOORS = {'memory': .80, 'culture': .83, 'character': .83}
HYBRID_FLOORS = {'memory': .87, 'culture': .86, 'character': .85}
HYBRID_MARGIN = .025
GREET = re.compile(r'(?i)\s*(chào|xin chào|hi|hello|hey)(?:\s+nguyệt)?[.!?\s]*')


def semantic_keys(domain, scores, *, limit=None):
    ranked = sorted(
        ((key, score) for key, score in scores.items() if key[0] == domain and score >= FLOORS[domain]),
        key=lambda item: (-item[1], item[0]),
    )
    if not ranked:
        return []
    top = ranked[0][1]
    return [key for key, score in ranked if score >= top - .045][:limit or LIMITS[domain]]


def rank(domain, query, lexical, scores, mode):
    if not query.strip() or GREET.fullmatch(query):
        return []
    semantic = semantic_keys(domain, scores)
    if mode == 'semantic':
        return semantic
    present = [key for key in lexical if key[0] == domain]
    high_signal = bool(meaningful_words(query))
    if not high_signal:
        return present[:LIMITS[domain]]
    if mode == 'hybrid':
        if present:
            return present[:4 if domain == 'culture' else LIMITS[domain]]
        best = semantic[0] if semantic else None
        if best is None or scores[best] < HYBRID_FLOORS[domain]:
            return []
        runner_up = max((score for key, score in scores.items() if key[0] == domain and key != best), default=-1.0)
        return [best] if scores[best] - runner_up >= HYBRID_MARGIN else []
    # A comparison arm without the conservative lexical-anchor policy.
    scores_by_rank = {}
    for sequence in (present, semantic):
        for position, key in enumerate(sequence, 1):
            scores_by_rank[key] = scores_by_rank.get(key, 0) + 1 / (10 + position)
    return sorted(scores_by_rank, key=lambda key: (-scores_by_rank[key], key))[:LIMITS[domain]]
