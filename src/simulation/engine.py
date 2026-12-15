"""Headless two-hour event replay. All synthetic response/quality proxies are labeled."""
import asyncio
from dataclasses import dataclass
import random

from src.cost_model import D, token_cost


@dataclass(frozen=True)
class Event:
    second: int
    kind: str
    viewer: str = ""
    text: str = ""
    salient: bool = False


def generate_events(duration=7200, seed=17):
    rng = random.Random(seed)
    events = [Event(0, "empty"), Event(600, "join", "viewer-01"),
              Event(1800, "five_viewers"), Event(3600, "surge"),
              Event(4200, "returning", "viewer-02", "Mình quay lại chuyện cái thìa nhé", True),
              Event(4500, "topic", "viewer-03", "Đổi sang chuyện mưa đi", True),
              Event(4800, "donation", "viewer-04", "Ủng hộ tự nguyện", True),
              Event(5000, "offensive", "viewer-05", "nội dung xúc phạm tổng hợp"),
              Event(5400, "network_failure"), Event(5460, "network_recovered"),
              Event(5700, "outage"), Event(5820, "provider_recovered"),
              Event(6100, "rate_limit"), Event(6130, "rate_limit_reset"),
              Event(6900, "budget_exhaustion")]
    for second in range(600, duration, 15):
        probability = .25 if second < 1800 else 1
        if rng.random() < probability:
            count = 5 if 3600 <= second < 3900 else 1
            for j in range(count):
                viewer = "viewer-01" if second < 1800 else f"viewer-{rng.randint(1,5):02}"
                events.append(Event(second+j, "chat", viewer, f"Tin nhắn tổng hợp {second}-{j}", rng.random() < .2))
    return sorted((e for e in events if e.second < duration), key=lambda e: e.second)


async def simulate(strategy, price, duration=7200, seed=17, realtime=False, budget_usd=D(1), events=None, tick_sleep=asyncio.sleep):
    if strategy not in ("every_message", "batch", "selective", "adaptive"):
        raise ValueError("Unknown attention strategy")
    if duration <= 0 or D(budget_usd) < 0:
        raise ValueError("Invalid simulation settings")
    events = generate_events(duration, seed) if events is None else events
    by_time = {}
    for event in events:
        by_time.setdefault(event.second, []).append(event)
    pending, delays, covered, trace = [], [], set(), []
    requests, input_tokens, output_tokens, failures = 0, 0, 0, 0
    spent, next_allowed, last_spoke = D(0), 0, -180
    unavailable, exhausted = False, False
    eligible = [e for e in events if e.kind in ("chat", "returning", "topic", "donation")]
    ticks = range(duration)
    for second in ticks:
        if realtime:
            await tick_sleep(1)  # cancellation and user feedback remain responsive
        for event in by_time.get(second, []):
            if event.kind in ("network_failure", "outage"):
                unavailable = True
            elif event.kind in ("network_recovered", "provider_recovered"):
                unavailable = False
            elif event.kind == "rate_limit":
                next_allowed = max(next_allowed, second+30)
            elif event.kind == "budget_exhaustion":
                exhausted = True
            elif event in eligible:
                pending.append(event)
        if exhausted or second < next_allowed:
            continue
        interval = 0 if strategy == "every_message" else 10 if strategy == "batch" else 30 if strategy == "selective" else (6 if len(pending) >= 5 else 40)
        idle_topic = not pending and second-last_spoke >= 180 and strategy in ("selective", "adaptive")
        ready = pending and (strategy == "every_message" or second-last_spoke >= interval or pending[0].salient and second-last_spoke >= 5)
        if not ready and not idle_topic:
            continue
        # Every-message baseline consumes one call per event, including burst messages.
        batch_count = len(pending) if strategy == "every_message" else 1
        for _ in range(batch_count):
            batch = pending[:1] if strategy == "every_message" else pending[:12]
            # Selective attention selects meaningful events and a waiting viewer fairly.
            if strategy == "selective" and batch:
                selected = [e for e in batch if e.salient]
                oldest = batch[0]
                if second-oldest.second >= 30 or not selected:
                    selected = [oldest] + [e for e in selected if e != oldest]
                batch = selected
            inp, out = 700 + 90*len(batch), 100
            estimate = token_cost(price, inp, out)
            if spent+estimate > D(budget_usd):
                exhausted = True
                break
            requests += 1
            spent += estimate  # conservative failed-attempt ceiling; not a provider invoice
            input_tokens += inp
            output_tokens += out if not unavailable else 0
            if unavailable:
                failures += 1
                next_allowed = second+30
                trace.append({"second": second, "event": "mock_network_failure"})
                break
            last_spoke = second
            for event in batch:
                pending.remove(event)
                covered.add(event)
                delays.append(second-event.second)
            trace.append({"second": second, "events": len(batch), "idle_topic": idle_topic, "cost_usd": str(estimate)})
    from src.benchmark.metrics import percentile
    return {"status": "MOCK_SIMULATION", "strategy": strategy, "duration_seconds": duration,
            "mode": "real_time" if realtime else "accelerated", "requests": requests, "failures": failures,
            "input_tokens_estimated": input_tokens, "output_tokens_estimated": output_tokens,
            "cost_usd_estimated": str(spent), "eligible_events": len(eligible), "covered_events": len(covered),
            "coverage": len(covered)/len(eligible) if eligible else None,
            "viewer_coverage": len({e.viewer for e in covered}) / len({e.viewer for e in eligible}) if eligible else None,
            "response_delay_p50_s": percentile(delays, .5), "response_delay_p95_s": percentile(delays, .95),
            "budget_exhausted": exhausted, "pending_events": len(pending), "trace": trace,
            "quality": "NOT RUN: coverage/delay are scheduling proxies, not conversational quality",
            "provider_performance": "NOT RUN: no external inference or TTS"}
