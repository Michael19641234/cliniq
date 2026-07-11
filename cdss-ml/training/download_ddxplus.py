"""
Fetches the real DDXPlus dataset (github.com/mila-iqia/ddxplus) and converts
it into the same schema `train.py` expects (one row per patient case, with
`symptoms`/`lab_values`/`chronic_flags` as JSON-encoded lists/dicts, plus
`age`, `gender`, `disease_label`), written to data/ddxplus_processed.csv.

Not run as part of the default build -- this is a large (~1.33M row)
download and a real training run afterwards is slow. To use it:

    python training/download_ddxplus.py
    python training/train.py --real

DDXPlus ships evidence/pathology metadata (evidences.json, conditions.json)
plus release_{train,validate,test}_patients.csv with each patient's binary
evidence codes, age, sex, and ground-truth pathology. This script:
  1. Downloads the release CSVs + JSON metadata from the GitHub repo/release.
  2. Maps DDXPlus's own evidence/pathology vocabulary onto ClinIQ's
     common.vocab.SYMPTOM_VOCAB / DISEASE_LABELS as closely as possible.
  3. Writes the combined, ClinIQ-shaped CSV that train.py --real consumes.

Because DDXPlus's native vocabulary doesn't line up 1:1 with ClinIQ's demo
symptom/disease list, step 2 requires a real mapping table maintained by
whoever runs this against the live dataset -- `SYMPTOM_NAME_MAP` and
`PATHOLOGY_NAME_MAP` below are starting points, not a complete mapping.
"""
import json
import sys
import zipfile
from pathlib import Path

import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from common.vocab import DISEASE_LABELS, SYMPTOM_VOCAB

DDXPLUS_RELEASE_URL = (
    "https://github.com/mila-iqia/ddxplus/releases/latest/download/release_train_patients.zip"
)
RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "ddxplus_raw"
OUTPUT_PATH = Path(__file__).resolve().parent.parent / "data" / "ddxplus_processed.csv"

# Extend these with the real DDXPlus evidence/pathology names before running
# against the live dataset -- see docstring above.
SYMPTOM_NAME_MAP = {name: name for name in SYMPTOM_VOCAB}
PATHOLOGY_NAME_MAP = {name: name for name in DISEASE_LABELS}


def download_release(url: str = DDXPLUS_RELEASE_URL, dest_dir: Path = RAW_DIR) -> Path:
    dest_dir.mkdir(parents=True, exist_ok=True)
    archive_path = dest_dir / "release_train_patients.zip"
    print(f"Downloading {url} ...")
    with requests.get(url, stream=True, timeout=60) as response:
        response.raise_for_status()
        with open(archive_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=1 << 20):
                f.write(chunk)
    with zipfile.ZipFile(archive_path) as zf:
        zf.extractall(dest_dir)
    print(f"Extracted DDXPlus release into {dest_dir}")
    return dest_dir


def convert_to_cliniq_schema(raw_dir: Path = RAW_DIR, output_path: Path = OUTPUT_PATH) -> pd.DataFrame:
    """Convert DDXPlus's evidence-encoded patient CSV into ClinIQ's schema.
    Requires release_train_patients.csv (from download_release) plus
    evidences.json/conditions.json for the evidence/pathology vocabularies.
    """
    patients_csv = raw_dir / "release_train_patients.csv"
    evidences_json = raw_dir / "evidences.json"
    conditions_json = raw_dir / "conditions.json"
    for path in (patients_csv, evidences_json, conditions_json):
        if not path.exists():
            raise FileNotFoundError(f"{path} not found -- run download_release() first.")

    evidences = json.loads(evidences_json.read_text())
    conditions = json.loads(conditions_json.read_text())
    raw_df = pd.read_csv(patients_csv)

    rows = []
    for _, row in raw_df.iterrows():
        evidence_codes = json.loads(row["EVIDENCES"]) if isinstance(row["EVIDENCES"], str) else []
        symptoms = [SYMPTOM_NAME_MAP[c] for c in evidence_codes if c in SYMPTOM_NAME_MAP]
        pathology = PATHOLOGY_NAME_MAP.get(row["PATHOLOGY"])
        if pathology is None:
            continue  # skip DDXPlus conditions outside ClinIQ's 49-class vocabulary

        rows.append(
            {
                "symptoms": json.dumps(symptoms),
                "lab_values": json.dumps({}),
                "age": int(row["AGE"]),
                "gender": "FEMALE" if str(row["SEX"]).upper().startswith("F") else "MALE",
                "chronic_flags": json.dumps([]),
                "disease_label": pathology,
            }
        )

    df = pd.DataFrame(rows)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"Wrote {len(df)} real DDXPlus rows to {output_path}")
    return df


if __name__ == "__main__":
    download_release()
    convert_to_cliniq_schema()
