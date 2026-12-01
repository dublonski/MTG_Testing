"""Load NDJSON files into BigQuery and create views, using the `bq` CLI.

The `bq` tool ships with the Google Cloud CLI and uses your `gcloud auth login`
credentials, so no Python client library or key file is needed.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_DIR = ROOT / "schemas"
VIEW_DIR = ROOT / "sql" / "views"

# Clustering only: in the BigQuery sandbox, date partitions expire 60 days after
# their partition date, which would silently delete historical events.
CLUSTERING = {
    "events": "event_date,event_type",
    "decks": "event_date,archetype",
    "deck_cards": "event_date,card_name",
    "matches": "event_date",
}


def _bq() -> str:
    exe = shutil.which("bq") or str(Path.home() / "google-cloud-sdk" / "bin" / "bq")
    if not Path(exe).exists():
        raise SystemExit("Could not find the `bq` tool. Install the Google Cloud CLI first.")
    return exe


def _run(args: list[str], stdin: str | None = None) -> str:
    bq = _bq()
    # bq shells out to gcloud for credentials, so make sure it's on PATH.
    env = dict(os.environ, PATH=str(Path(bq).parent) + os.pathsep + os.environ.get("PATH", ""))
    proc = subprocess.run([bq, "--quiet", *args], input=stdin, text=True,
                          capture_output=True, env=env)
    if proc.returncode != 0:
        raise RuntimeError(f"bq {' '.join(args[:3])} failed:\n{proc.stdout}\n{proc.stderr}")
    return proc.stdout


def ensure_dataset(project: str, dataset: str, location: str) -> None:
    existing = _run(["ls", "--format=json", f"--project_id={project}"]) or "[]"
    names = {d["datasetReference"]["datasetId"] for d in json.loads(existing)}
    if dataset not in names:
        _run(["mk", "--dataset", f"--location={location}",
              "--description=Pauper metagame data from MTGO decklists + Scryfall",
              f"{project}:{dataset}"])


def write_ndjson(rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")


def load_table(project: str, dataset: str, table: str, rows: list[dict], out_dir: Path) -> None:
    data_file = out_dir / f"{table}.ndjson"
    write_ndjson(rows, data_file)
    args = ["load", "--replace", "--source_format=NEWLINE_DELIMITED_JSON",
            f"--project_id={project}"]
    if table in CLUSTERING:
        args.append(f"--clustering_fields={CLUSTERING[table]}")
    args += [f"{project}:{dataset}.{table}", str(data_file), str(SCHEMA_DIR / f"{table}.json")]
    _run(args)


def create_views(project: str, dataset: str) -> list[str]:
    created = []
    for sql_file in sorted(VIEW_DIR.glob("*.sql")):
        sql = sql_file.read_text().replace("${project}", project).replace("${dataset}", dataset)
        _run(["query", "--use_legacy_sql=false", f"--project_id={project}"], stdin=sql)
        created.append(sql_file.stem)
    return created
