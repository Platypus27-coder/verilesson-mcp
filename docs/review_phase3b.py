"""Generate each enabled topic in Conda through the same backend as Studio."""
from concurrent.futures import ThreadPoolExecutor

from docs.review_phase3a import check_lesson
from studio.service import generate
from topics.registry import TOPICS


def review(args):
    key, level, duration = args
    workspace = generate(dict(mode="MOCK", topic=key, level=level, duration=duration))
    result, report = workspace["lesson"], workspace["report"]
    check_lesson(workspace)
    assert workspace["topic"]["id"] == key
    assert report["usage"]["calls"] == 0
    assert report["release"] == "DRAFT_WITH_WARNINGS"
    assert len(result["warnings"]) == 2, result["warnings"]
    assert result["brief"]["duration_mins"] == duration
    assert result["brief"]["class_level"] == level
    print(key, level, duration, report["run_id"], "PASS", flush=True)


def main():
    profiles = ("Foundation", "Mixed", "Extended")
    durations = (40, 45, 50, 60)
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(review, [(key, profiles[i % 3], durations[i % 4]) for i, key in enumerate(TOPICS)]))
    print(f"{len(TOPICS)} topics passed end-to-end.", flush=True)


if __name__ == "__main__":
    main()
