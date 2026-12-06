"""Build the self-contained Harbor memory attribution dashboard from local run logs."""

import argparse
import json
from pathlib import Path

from plotly.offline import get_plotlyjs

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / "evidence"
STUDIES = {
    "staging": ("Staging expiry probe", "harbor-staging-boundary-v2.jsonl"),
    "clarified": ("Clarified pilot", "harbor-pilot-v4.jsonl"),
    "original": ("Original pilot", "harbor-pilot-v3.jsonl"),
}
FIELDS = (
    "task",
    "condition",
    "repeat",
    "status",
    "model",
    "ordered_notes",
    "input",
    "raw_response",
    "expected",
    "substitute_expected",
    "operational",
    "substitute",
    "latency_seconds",
    "usage",
    "max_output_tokens",
)


def load_study(directory: Path, title: str, filename: str) -> dict:
    records = []
    seen = set()
    with (directory / filename).open(encoding="utf-8-sig") as stream:
        for line in stream:
            if not line.strip():
                continue
            row = json.loads(line)
            key = row["task"], row["condition"], row["repeat"]
            if key in seen:
                raise ValueError(f"Duplicate run in {filename}: {key}")
            seen.add(key)
            records.append({field: row.get(field) for field in FIELDS})
    if not records:
        raise ValueError(f"No runs in {filename}")
    return {"title": title, "source": filename, "runs": records}


def build(data_dir: Path, output: Path) -> None:
    studies = {key: load_study(data_dir, *study) for key, study in STUDIES.items()}
    # Prevent input or model text from closing the embedded JSON script tag.
    data = json.dumps(studies, ensure_ascii=False).replace("<", r"\u003c")
    template = (HERE / "dashboard.html.in").read_text(encoding="utf-8")
    prefix, scripts = template.split("<!-- PLOTLY -->", 1)
    middle, suffix = scripts.split("<!-- RUN_DATA -->", 1)
    plotly = "\n".join(line.rstrip() for line in get_plotlyjs().split("\n"))
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(prefix + plotly + middle + data + suffix, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=EVIDENCE)
    parser.add_argument("--output", type=Path, default=HERE / "index.html")
    args = parser.parse_args()
    build(args.data_dir, args.output)
    print(args.output)


if __name__ == "__main__":
    main()
