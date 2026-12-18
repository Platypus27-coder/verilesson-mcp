"""Validate and replay each enabled Math topic using anonymous LIVE inputs."""
from itertools import cycle

from docs.review_phase3a import check_lesson
from studio.service import generate
from topics.registry import TOPICS


def main():
    profiles = cycle((("Foundation", 40), ("Mixed", 50), ("Extended", 60)))
    failures = []
    for topic in TOPICS.values():
        if not topic.live:
            continue
        level, minutes = next(profiles)
        args = dict(topic=topic.id, mode="LIVE_FREE", level=level, duration=minutes,
                    goals=topic.concept, focus="Use approachable values and follow the requested class profile.")
        print(f"{topic.id} {level} {minutes} START", flush=True)
        try:
            live = generate(args)
            report = live["report"]
            check_lesson(live)
            assert len(live["lesson"]["warnings"]) == 2, live["lesson"]["warnings"]
            assert report["usage"]["calls"] == 1 and report["usage"]["cost_usd"] == 0
            assert report["usage"]["requests"][0]["status_code"] == 200
            replay = generate(dict(mode="REPLAY", recording=report["run_id"]))
            check_lesson(replay)
            assert replay["report"]["usage"]["calls"] == 0
            for group in ("worked_examples", "diagnostics", "tiered_exercises"):
                assert replay["lesson"][group] == live["lesson"][group]
            print(topic.id, report["run_id"], report["usage"]["total_tokens"], "tokens · PASS", flush=True)
        except Exception as exc:
            print(f"{topic.id} FAILED: {exc}", flush=True)
            failures.append(topic.id)
    if failures:
        raise SystemExit("Live pilot failed: " + ", ".join(failures))


if __name__ == "__main__":
    main()
