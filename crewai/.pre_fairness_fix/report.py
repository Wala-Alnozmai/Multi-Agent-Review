"""Aggregation, statistics, and reporting across runs.

Collects every ``evaluation.json`` under a results root and produces:
  - a tidy CSV (one row per run x metric) for external analysis,
  - per-(config, case study) means and variation,
  - pairwise comparisons (C1 vs C2, C2 vs C3) with effect sizes and
    Holm-Bonferroni correction, as specified in the evaluation protocol.

Statistics are computed with the standard library only, so the analysis runs
anywhere the pipeline runs. With a single run per condition no test is
possible; the module says so instead of emitting a meaningless p-value.
"""

from __future__ import annotations

import csv
import itertools
import json
import math
import pathlib
import statistics
from typing import Any

METRICS = ["completeness", "consistency"]


def collect(results_root: pathlib.Path) -> list[dict[str, Any]]:
    """Load every evaluation.json under the results tree."""
    rows: list[dict[str, Any]] = []
    for path in sorted(results_root.rglob("evaluation.json")):
        data = json.loads(path.read_text())
        b = data.get("build") or {}
        row = {
            "run_dir": str(path.parent),
            "config": data["config"],
            "case_study": data["case_study"],
            "seed": data["seed"],
            "completeness": data["completeness"],
            "consistency": data["consistency"],
            "compile_ok": b.get("compile_ok", False),
            "tests_total": b.get("tests_total", 0),
            "tests_failed": b.get("tests_failed", 0),
            "tests_errors": b.get("tests_errors", 0),
        }
        for task_id, v in (data.get("task_validity") or {}).items():
            row[f"V_{task_id}"] = v
        rows.append(row)
    return rows


def write_csv(rows: list[dict[str, Any]], path: pathlib.Path) -> None:
    if not rows:
        path.write_text("")
        return
    fields: list[str] = []
    for row in rows:
        for k in row:
            if k not in fields:
                fields.append(k)
    with path.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Mean, SD, and n per (config, case study, metric)."""
    groups: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for row in rows:
        groups.setdefault((row["config"], row["case_study"]), []).append(row)

    summary: dict[str, Any] = {}
    for (config, case), items in sorted(groups.items()):
        entry: dict[str, Any] = {"n": len(items)}
        for metric in METRICS:
            values = [i[metric] for i in items]
            entry[metric] = {
                "mean": round(statistics.fmean(values), 4),
                "sd": round(statistics.stdev(values), 4) if len(values) > 1 else None,
                "values": values,
            }
        entry["compile_ok_rate"] = round(
            sum(1 for i in items if i["compile_ok"]) / len(items), 4
        )
        summary[f"{config}|{case}"] = entry
    return summary


# ------------------------------------------------------------------- statistics


def _mannwhitney_u(a: list[float], b: list[float]) -> tuple[float, float]:
    """Two-sided Mann-Whitney U with a normal approximation and tie correction."""
    combined = sorted([(v, 0) for v in a] + [(v, 1) for v in b])
    ranks: list[float] = [0.0] * len(combined)
    i = 0
    tie_term = 0.0
    while i < len(combined):
        j = i
        while j + 1 < len(combined) and combined[j + 1][0] == combined[i][0]:
            j += 1
        avg_rank = (i + j) / 2 + 1
        for k in range(i, j + 1):
            ranks[k] = avg_rank
        t = j - i + 1
        if t > 1:
            tie_term += t**3 - t
        i = j + 1

    r1 = sum(r for r, (_, g) in zip(ranks, combined) if g == 0)
    n1, n2 = len(a), len(b)
    u1 = r1 - n1 * (n1 + 1) / 2
    u = min(u1, n1 * n2 - u1)

    n = n1 + n2
    mu = n1 * n2 / 2
    sigma_sq = (n1 * n2 / 12) * ((n + 1) - tie_term / (n * (n - 1))) if n > 1 else 0.0
    if sigma_sq <= 0:
        return u, 1.0
    z = (u - mu + 0.5) / math.sqrt(sigma_sq)
    p = 2 * (1 - _norm_cdf(abs(z)))
    return u, min(1.0, max(0.0, p))


def _norm_cdf(x: float) -> float:
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def _wilcoxon(a: list[float], b: list[float]) -> tuple[float, float]:
    """Two-sided Wilcoxon signed-rank on paired observations (normal approx.)."""
    diffs = [x - y for x, y in zip(a, b) if x != y]
    n = len(diffs)
    if n == 0:
        return 0.0, 1.0
    order = sorted(range(n), key=lambda i: abs(diffs[i]))
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and abs(diffs[order[j + 1]]) == abs(diffs[order[i]]):
            j += 1
        avg = (i + j) / 2 + 1
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    w_plus = sum(r for d, r in zip(diffs, ranks) if d > 0)
    w_minus = sum(r for d, r in zip(diffs, ranks) if d < 0)
    w = min(w_plus, w_minus)
    mu = n * (n + 1) / 4
    sigma = math.sqrt(n * (n + 1) * (2 * n + 1) / 24)
    if sigma == 0:
        return w, 1.0
    z = (w - mu + 0.5) / sigma
    return w, min(1.0, max(0.0, 2 * (1 - _norm_cdf(abs(z)))))


def _cliffs_delta(a: list[float], b: list[float]) -> float:
    """Non-parametric effect size in [-1, 1]; robust for small n."""
    if not a or not b:
        return 0.0
    gt = sum(1 for x in a for y in b if x > y)
    lt = sum(1 for x in a for y in b if x < y)
    return (gt - lt) / (len(a) * len(b))


def _holm(pvalues: list[float]) -> list[float]:
    """Holm-Bonferroni step-down adjusted p-values."""
    m = len(pvalues)
    order = sorted(range(m), key=lambda i: pvalues[i])
    adjusted = [0.0] * m
    running = 0.0
    for rank, idx in enumerate(order):
        val = (m - rank) * pvalues[idx]
        running = max(running, min(1.0, val))
        adjusted[idx] = round(running, 6)
    return adjusted


def compare(rows: list[dict[str, Any]], pairs: list[tuple[str, str]] | None = None) -> dict[str, Any]:
    """Pairwise config comparisons per case study and metric, Holm-corrected."""
    configs = sorted({r["config"] for r in rows})
    cases = sorted({r["case_study"] for r in rows})
    pairs = pairs or list(itertools.combinations(configs, 2))

    tests: list[dict[str, Any]] = []
    for case in cases:
        for left, right in pairs:
            a_rows = sorted(
                [r for r in rows if r["config"] == left and r["case_study"] == case],
                key=lambda r: r["seed"],
            )
            b_rows = sorted(
                [r for r in rows if r["config"] == right and r["case_study"] == case],
                key=lambda r: r["seed"],
            )
            if not a_rows or not b_rows:
                continue
            paired = [r["seed"] for r in a_rows] == [r["seed"] for r in b_rows]
            for metric in METRICS:
                a = [r[metric] for r in a_rows]
                b = [r[metric] for r in b_rows]
                entry: dict[str, Any] = {
                    "case_study": case,
                    "comparison": f"{left} vs {right}",
                    "metric": metric,
                    "n_left": len(a),
                    "n_right": len(b),
                    "mean_left": round(statistics.fmean(a), 4),
                    "mean_right": round(statistics.fmean(b), 4),
                    "cliffs_delta": round(_cliffs_delta(a, b), 4),
                }
                if min(len(a), len(b)) < 2:
                    entry["test"] = "none"
                    entry["note"] = (
                        "only one run per condition — no inferential test is "
                        "possible; report descriptively"
                    )
                    entry["p"] = None
                elif paired:
                    stat, p = _wilcoxon(a, b)
                    entry.update({"test": "wilcoxon_signed_rank", "statistic": stat, "p": round(p, 6)})
                else:
                    stat, p = _mannwhitney_u(a, b)
                    entry.update({"test": "mann_whitney_u", "statistic": stat, "p": round(p, 6)})
                tests.append(entry)

    testable = [t for t in tests if t.get("p") is not None]
    if testable:
        adjusted = _holm([t["p"] for t in testable])
        for t, p_adj in zip(testable, adjusted):
            t["p_holm"] = p_adj
    return {"tests": tests, "n_corrected": len(testable)}


# ---------------------------------------------------------------------- report


def build_report(results_root: pathlib.Path) -> dict[str, Any]:
    rows = collect(results_root)
    report = {
        "n_runs": len(rows),
        "summary": summarize(rows),
        "comparisons": compare(rows),
        "rows": rows,
    }
    write_csv(rows, results_root / "runs.csv")
    (results_root / "report.json").write_text(json.dumps(report, indent=2))
    (results_root / "report.md").write_text(render_markdown(report))
    return report


def render_markdown(report: dict[str, Any]) -> str:
    lines = ["# Experiment report", "", f"Runs collected: **{report['n_runs']}**", ""]
    metric_headers = " | ".join(m.capitalize() for m in METRICS)
    separator = " | ".join(["---"] * (3 + len(METRICS) + 1))
    lines += ["## Final-output metrics", "",
              f"| Config | Case study | n | {metric_headers} | Compile rate |",
              f"|{separator}|"]
    for key, entry in report["summary"].items():
        config, case = key.split("|")

        def cell(metric: str) -> str:
            m = entry.get(metric)
            if not m:
                return "—"
            return f"{m['mean']:.3f}" + (f" ± {m['sd']:.3f}" if m["sd"] is not None else "")

        metric_cells = " | ".join(cell(m) for m in METRICS)
        lines.append(
            f"| {config} | {case} | {entry['n']} | {metric_cells} | {entry.get('compile_ok_rate', 0.0):.2f} |"
        )

    tests = report["comparisons"]["tests"]
    if tests:
        lines += ["", "## Pairwise comparisons", "",
                  "| Case study | Comparison | Metric | Mean L | Mean R | Cliff's δ | Test | p | p (Holm) |",
                  "|---|---|---|---|---|---|---|---|---|"]
        for t in tests:
            p = "—" if t.get("p") is None else f"{t['p']:.4f}"
            p_adj = f"{t['p_holm']:.4f}" if "p_holm" in t else "—"
            lines.append(
                f"| {t['case_study']} | {t['comparison']} | {t['metric']} | "
                f"{t['mean_left']:.3f} | {t['mean_right']:.3f} | {t['cliffs_delta']:+.3f} | "
                f"{t['test']} | {p} | {p_adj} |"
            )
    if report["n_runs"] and all(
        e["n"] < 2 for e in report["summary"].values()
    ):
        lines += ["", "> Single run per condition: differences are descriptive only. "
                      "Add seeds before drawing statistical conclusions."]
    return "\n".join(lines) + "\n"
