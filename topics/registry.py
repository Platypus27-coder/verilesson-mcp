"""Topic metadata shared by generation, curriculum checks, export and Studio."""
from dataclasses import dataclass
import json
from pathlib import Path

ROOT = Path(__file__).parent
MATH = "HK_EDB_SS_MATH_CP"
DEFAULT_ID = "quadratics"
CURRICULUM = ROOT.parent / "curriculum"


@dataclass(frozen=True)
class Source:
    subject: str
    directory: str
    id_format: str
    aliases: dict[str, str] | None = None
    framework: str = "Hong Kong curriculum"
    region: str = "Hong Kong"
    stage: str = "Senior Secondary"
    part: str = "Compulsory Part"
    authority: str = "EDB"

    @property
    def metadata(self):
        return CURRICULUM / self.directory / "metadata.jsonl"

    def evidence(self, label):
        if self.aliases and label in self.aliases:
            return self.aliases[label]
        suffix = label.replace(".", "_").replace(" (Note)", "_NOTE")
        return self.id_format.format(unit=label.split(".")[0], label=suffix)


SOURCES = {name: Source(**row) for name, row in json.loads((ROOT / "sources.json").read_text("utf-8")).items()}
VERSIONS = {name: json.loads(source.metadata.with_name("provenance.json").read_text("utf-8"))["source_version"]
            for name, source in SOURCES.items()}


@dataclass(frozen=True)
class Topic:
    id: str
    title: str
    unit: str
    strand: str
    concept: str
    explore: str
    curriculum: str
    skills: list
    examples: list
    visual: str
    note: str = ""
    live: bool = False
    diagnostic_options: dict[str, list[str]] | None = None
    diagnostic_focus: dict[str, str] | None = None
    textbook: str | None = None
    textbook_url: str | None = None

    @property
    def source(self):
        return SOURCES[self.curriculum]

    @property
    def subject(self):
        return self.source.subject

    @property
    def objective_prefix(self):
        return "LO " if self.subject == "Mathematics" and self.source.authority == "EDB" else ""

    @property
    def version(self):
        return VERSIONS[self.curriculum]

    @property
    def labels(self):
        if self.id == DEFAULT_ID:
            return ["1.1", "1.4", "1.5"]
        return list(dict.fromkeys(label for _, label, _ in self.skills))

    def evidence(self, label):
        return self.source.evidence(label)

    @property
    def allowed_evidence(self):
        labels = ["1.1", "1.2", "1.3", "1.4", "1.5", "1.5 (Note)", "1.6", "1.7", "8.3"]
        return {self.evidence(label) for label in (labels if self.id == DEFAULT_ID else self.labels)}

    def display(self):
        return dict(id=self.id, title=self.title, subject=self.subject, strand=self.strand,
                    concept=self.concept, explore=self.explore, unit=self.unit, note=self.note,
                    framework=self.source.framework, region=self.source.region, stage=self.source.stage,
                    authority=self.source.authority, objective_prefix=self.objective_prefix,
                    textbook=self.textbook, textbook_url=self.textbook_url, modes=self.modes)

    @property
    def modes(self):
        return ["MOCK", "LIVE_FREE", "REPLAY"] if self.live or self.id == DEFAULT_ID else ["MOCK"]


TOPICS = {topic.id: topic for topic in [
    Topic(DEFAULT_ID, "Quadratic equations", "1. Quadratic equations in one unknown", "Algebra",
          "A quadratic may have zero, one or two distinct real roots.", "Compare the roots and x-intercepts.",
          MATH, [], [], "parabola"),
    *(Topic(**row) for row in json.loads((ROOT / "lessons.json").read_text("utf-8"))),
]}
BY_UNIT = {(t.curriculum, t.unit): t for t in TOPICS.values()}


def topic_for_brief(brief):
    topic = BY_UNIT.get((brief.curriculum_id, brief.learning_unit))
    if topic is None or brief.curriculum_version != topic.version:
        raise ValueError("Unsupported curriculum, version or unit.")
    if not brief.target_labels or not set(brief.target_labels) <= {
        *topic.labels, *(["1.2", "1.3", "1.6", "1.7", "8.3"] if topic.id == DEFAULT_ID else [])
    }:
        raise ValueError("Unsupported learning objective for this topic.")
    return topic


def catalog():
    lesson_entries = [t.display() for t in TOPICS.values()]
    reference_entries = json.loads((ROOT / "library.json").read_text("utf-8"))
    return lesson_entries + [dict(row, modes=[]) for row in reference_entries]
