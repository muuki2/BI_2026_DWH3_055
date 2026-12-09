# Paste into: "Initial data collection" cell, between >>> YOUR CODE >>> markers.
# The UCI dataset URL registered in T4B is a web page, so DataCollection cannot
# download it itself; we fetch the zip from UCI's static endpoint, verify the
# checksum, extract next to the notebook, and hand the CSV to the trace with
# s.use_file(). (Requires the dataset box variable to be online_news_csv.)

import hashlib
import urllib.request
import zipfile
from pathlib import Path

ZIP_URL = "https://archive.ics.uci.edu/static/public/332/online+news+popularity.zip"
CSV_REL = Path("OnlineNewsPopularity") / "OnlineNewsPopularity.csv"
CSV_SHA256 = "b66d9088632308cc27fa35af847650d174a5a50503987c4e511de94a99d1c218"

if not CSV_REL.exists():
    zip_path, _ = urllib.request.urlretrieve(ZIP_URL, "online_news_popularity.zip")
    with zipfile.ZipFile(zip_path) as z:
        z.extractall(".")
digest = hashlib.sha256(CSV_REL.read_bytes()).hexdigest()
assert digest == CSV_SHA256, f"checksum mismatch: {digest}"
print(f"Dataset file OK: {CSV_REL} (sha256 {digest[:12]}...)")

s.use_file(str(CSV_REL))
s.note("Fetched as zip from the UCI static endpoint "
       "https://archive.ics.uci.edu/static/public/332/online+news+popularity.zip; "
       "SHA-256 of the CSV verified against the value recorded at first download "
       "(2026-12-09). License CC BY 4.0. Cite: Fernandes, Vinagre & Cortez, "
       "A Proactive Intelligent Decision Support System for Predicting the "
       "Popularity of Online News, EPIA 2015.")
s.note("39,644 articles x 61 attributes: 58 predictive, 2 non-predictive "
       "(url, timedelta), target = shares. All numeric, no missing values. "
       "Articles published on Mashable.com Jan 2013 - Jan 2015, shares counted "
       "at crawl time (2015-01-08).")
# TODO: replace with your real stakeholder IRI from the generated STAKEHOLDER list
s.associatedWith("res:student_a")
