# Paste into: "01 Data Ingestion" cell (uses online_news_csv, produces raw_data),
# between the >>> YOUR CODE >>> markers.

import pandas as pd

raw_data = pd.read_csv(online_news_csv)
# Every header except 'url' carries a leading space in the raw CSV; normalize
# once here so all later steps and the provenance use clean attribute names.
raw_data.columns = [c.strip() for c in raw_data.columns]
print(f"raw_data: {raw_data.shape[0]} rows x {raw_data.shape[1]} columns")

s.note("Read with pandas.read_csv, no type coercion needed: all 60 non-url "
       "attributes parse as numeric. Header names in the raw CSV have a "
       "leading space (e.g. ' timedelta'); stripped on ingestion so that "
       "attribute names are clean in all downstream traces.")
s.note("Row count 39,644 matches the UCI documentation; url is unique per row, "
       "so one row = one article.")
s.associatedWith("res:student_a")
# REPOSITORY and CODE_LICENSE are set in the YOUR CODE block of the Project setup cell.
s.add("sc:codeRepository", REPOSITORY)
s.add("sc:license", CODE_LICENSE)
