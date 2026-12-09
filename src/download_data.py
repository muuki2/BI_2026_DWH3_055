"""Download the Online News Popularity dataset (UCI #332) into data/raw/.

Idempotent: skips the download when the CSV is already present and its
SHA-256 checksum matches. The same logic goes into the notebook's
"Initial data collection" cell, so the dataset file the provenance records
(cr:FileObject with sc:sha256) is byte-identical to the one explored here.

Source:  https://archive.ics.uci.edu/dataset/332/online+news+popularity
License: CC BY 4.0
Citation: K. Fernandes, P. Vinagre and P. Cortez. A Proactive Intelligent
Decision Support System for Predicting the Popularity of Online News.
EPIA 2015, Coimbra, Portugal.
"""

import hashlib
import urllib.request
import zipfile
from pathlib import Path

ZIP_URL = "https://archive.ics.uci.edu/static/public/332/online+news+popularity.zip"
RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
ZIP_PATH = RAW_DIR / "online_news_popularity.zip"
CSV_PATH = RAW_DIR / "OnlineNewsPopularity" / "OnlineNewsPopularity.csv"
CSV_SHA256 = "b66d9088632308cc27fa35af847650d174a5a50503987c4e511de94a99d1c218"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> Path:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    if CSV_PATH.exists() and sha256(CSV_PATH) == CSV_SHA256:
        print(f"Dataset already present and checksum OK: {CSV_PATH}")
        return CSV_PATH
    print(f"Downloading {ZIP_URL} ...")
    urllib.request.urlretrieve(ZIP_URL, ZIP_PATH)
    with zipfile.ZipFile(ZIP_PATH) as z:
        z.extractall(RAW_DIR)
    actual = sha256(CSV_PATH)
    if actual != CSV_SHA256:
        raise RuntimeError(
            f"Checksum mismatch for {CSV_PATH}:\n  expected {CSV_SHA256}\n  got      {actual}"
        )
    print(f"Downloaded and verified: {CSV_PATH}")
    return CSV_PATH


if __name__ == "__main__":
    main()
