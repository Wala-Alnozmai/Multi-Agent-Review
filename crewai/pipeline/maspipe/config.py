"""Configuration loading for pipeline runs.

A run is fully determined by (config, case_study, seed). The config file pins
the per-task model assignment, decoding settings, and review-loop limits; the
case study supplies the system description and the machine-readable ground
truth used by the evaluator.
"""

from __future__ import annotations

import copy
import dataclasses
import hashlib
import json
import pathlib
from typing import Any

import yaml

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
CONFIG_DIR = REPO_ROOT / "pipeline" / "configs"
CASE_STUDY_DIR = REPO_ROOT / "case_studies"

TASK_IDS_NINE = ["T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8", "T9"]
TASK_IDS_SIX  = ["T1", "T2", "T3", "T4", "T5", "T6"]
TASK_IDS = TASK_IDS_NINE   # kept for backward compat; pipeline uses config.task_ids


@dataclasses.dataclass(frozen=True)
class ModelSpec:
    """An immutable pointer to one served model plus its decoding settings."""

    model: str
    base_url: str = "http://localhost:11434"
    provider: str = "ollama"
    temperature: float = 0.0
    top_p: float = 1.0
    seed: int | None = None
    num_ctx: int | None = None
    max_tokens: int | None = None

    def with_seed(self, seed: int) -> "ModelSpec":
        return dataclasses.replace(self, seed=seed)

    @property
    def litellm_model(self) -> str:
        """CrewAI/LiteLLM identifier, e.g. ``ollama/llama3:8b``."""
        if "/" in self.model:
            return self.model
        return f"{self.provider}/{self.model}"


@dataclasses.dataclass(frozen=True)
class RunConfig:
    """A complete, reproducible experimental condition."""

    name: str
    label: str
    description: str
    models: dict[str, ModelSpec]          # task id -> model
    controller: ModelSpec | None
    max_iterations: int                   # N: producer/reviewer review rounds
    max_retries: int                      # M: regeneration attempts per round
    upstream_char_limit: int | None       # None = pass full upstream artifacts
    judge: ModelSpec | None               # semantic evaluator ("LLM judge")
    controller_policy: dict[str, Any] = dataclasses.field(default_factory=dict)
    task_set: str = "nine_step"   # "nine_step" | "six_step"
    orchestrator_mode: bool = False  # NEW: Enable HADES-style orchestrator
    orchestrator_policy: dict[str, Any] = dataclasses.field(default_factory=dict)  # NEW
    raw: dict[str, Any] = dataclasses.field(default_factory=dict, repr=False)

    @property
    def task_ids(self) -> list[str]:
        from .config import TASK_IDS_SIX, TASK_IDS_NINE
        return TASK_IDS_SIX if self.task_set == "six_step" else TASK_IDS_NINE

    def model_for(self, task_id: str) -> ModelSpec:
        return self.models[task_id]

    @property
    def is_homogeneous(self) -> bool:
        return len({m.litellm_model for m in self.models.values()}) == 1

    def fingerprint(self) -> str:
        """Stable hash of everything that can change generated output."""
        payload = {
            "name": self.name,
            "models": {
                t: dataclasses.asdict(m) for t, m in sorted(self.models.items())
            },
            "controller": dataclasses.asdict(self.controller) if self.controller else None,
            "max_iterations": self.max_iterations,
            "max_retries": self.max_retries,
            "upstream_char_limit": self.upstream_char_limit,
        }
        blob = json.dumps(payload, sort_keys=True).encode()
        return hashlib.sha256(blob).hexdigest()[:12]


def friendly_llm_error(exc: Exception, spec: "ModelSpec") -> str:
    """Rewrite CrewAI's generic client wording so logs name the real target.

    CrewAI serves Ollama through a subclass of its OpenAI provider (they share
    the OpenAI Python SDK client), so any connection failure is logged as
    "Failed to connect to OpenAI API" even though no OpenAI endpoint is ever
    involved. Swap in the configured Ollama base_url so the message doesn't
    mislead readers into suspecting an OpenAI key or network issue.
    """
    msg = f"{type(exc).__name__}: {exc}"
    if spec.provider in ("ollama", "ollama_chat") and "OpenAI API" in msg:
        return msg.replace("OpenAI API", f"Ollama server ({spec.base_url})")
    return msg


@dataclasses.dataclass(frozen=True)
class CaseStudy:
    """A toy system specification plus its grading anchor."""

    key: str
    name: str
    system_description: str
    ground_truth: dict[str, Any]
    root: pathlib.Path

    @property
    def actors(self) -> list[str]:
        return list(self.ground_truth.get("actors", []))

    @property
    def concepts(self) -> list[dict[str, Any]]:
        return list(self.ground_truth.get("concepts", []))

    @property
    def operations(self) -> list[dict[str, Any]]:
        return list(self.ground_truth.get("operations", []))

    @property
    def invariants(self) -> list[dict[str, Any]]:
        return list(self.ground_truth.get("invariants", []))

    @property
    def requirements(self) -> list[dict[str, Any]]:
        return list(self.ground_truth.get("requirements", []))


def _model_from(entry: Any, defaults: dict[str, Any]) -> ModelSpec:
    """Build a ModelSpec from a string shorthand or a mapping, over defaults."""
    merged = dict(defaults)
    if isinstance(entry, str):
        merged["model"] = entry
    elif isinstance(entry, dict):
        merged.update(entry)
    else:
        raise TypeError(f"model entry must be str or mapping, got {type(entry)!r}")
    fields = {f.name for f in dataclasses.fields(ModelSpec)}
    unknown = set(merged) - fields
    if unknown:
        raise ValueError(f"unknown model settings: {sorted(unknown)}")
    return ModelSpec(**merged)


def load_config(name_or_path: str | pathlib.Path) -> RunConfig:
    """Load a configuration by name (``c1_homogeneous``) or explicit path."""
    path = pathlib.Path(name_or_path)
    if not path.exists():
        candidate = CONFIG_DIR / f"{name_or_path}.yaml"
        if not candidate.exists():
            available = sorted(p.stem for p in CONFIG_DIR.glob("*.yaml"))
            raise FileNotFoundError(
                f"no config {name_or_path!r}; available: {available}"
            )
        path = candidate

    data = yaml.safe_load(path.read_text())
    defaults = data.get("model_defaults", {}) or {}

    task_set = data.get("task_set", "nine_step")
    active_ids = TASK_IDS_SIX if task_set == "six_step" else TASK_IDS_NINE

    assignment = data.get("models", {}) or {}
    if "all" in assignment:
        shared = assignment["all"]
        models = {t: _model_from(shared, defaults) for t in active_ids}
        # Per-task overrides remain legal even under an ``all`` shorthand.
        for task_id in active_ids:
            if task_id in assignment:
                models[task_id] = _model_from(assignment[task_id], defaults)
    else:
        missing = [t for t in active_ids if t not in assignment]
        if missing:
            raise ValueError(f"config {path.name} is missing models for {missing}")
        models = {t: _model_from(assignment[t], defaults) for t in active_ids}

    controller = data.get("controller")
    controller_spec = _model_from(controller, defaults) if controller else None

    judge = data.get("judge")
    judge_spec = _model_from(judge, defaults) if judge else None

    review = data.get("review", {}) or {}
    return RunConfig(
        name=data.get("name", path.stem),
        label=data.get("label", path.stem),
        description=data.get("description", ""),
        models=models,
        controller=controller_spec,
        max_iterations=int(review.get("max_iterations", 5)),
        max_retries=int(review.get("max_retries", 5)),
        upstream_char_limit=review.get("upstream_char_limit"),
        judge=judge_spec,
        controller_policy=data.get("controller_policy", {}) or {},
        task_set=task_set,
        orchestrator_mode=data.get("orchestrator_mode", False),  # NEW
        orchestrator_policy=data.get("orchestrator_policy", {}) or {},  # NEW
        raw=copy.deepcopy(data),
    )


def load_case_study(key: str) -> CaseStudy:
    """Load a case study by directory key, e.g. ``cs1_ucras``."""
    root = CASE_STUDY_DIR / key
    if not root.is_dir():
        available = sorted(p.name for p in CASE_STUDY_DIR.iterdir() if p.is_dir())
        raise FileNotFoundError(f"no case study {key!r}; available: {available}")

    gt_path = root / "ground_truth.yaml"
    if not gt_path.exists():
        raise FileNotFoundError(
            f"{key} has no ground_truth.yaml — the evaluator needs a "
            "machine-readable grading anchor"
        )
    ground_truth = yaml.safe_load(gt_path.read_text())

    description = _extract_system_description(root / "system_description.md")
    return CaseStudy(
        key=key,
        name=ground_truth.get("name", key),
        system_description=description,
        ground_truth=ground_truth,
        root=root,
    )


def _extract_system_description(path: pathlib.Path) -> str:
    """Pull the prose under '## System Description' out of the markdown file.

    Only that section is fed to T1; the rationale section below it explains the
    experimental design and must never reach the agents.
    """
    text = path.read_text()
    lines = text.splitlines()
    out: list[str] = []
    capturing = False
    for line in lines:
        if line.startswith("## "):
            capturing = line.lower().startswith("## system description")
            continue
        if line.startswith("# "):
            continue
        if capturing:
            out.append(line)
    body = "\n".join(out).strip()
    if not body:
        raise ValueError(f"{path} has no '## System Description' section")
    return body


def available_configs() -> list[str]:
    return sorted(p.stem for p in CONFIG_DIR.glob("*.yaml"))


def available_case_studies() -> list[str]:
    return sorted(
        p.name for p in CASE_STUDY_DIR.iterdir()
        if p.is_dir() and (p / "ground_truth.yaml").exists()
    )
