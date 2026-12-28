"""Run from repository root with python verify_evaluation.py RUN_ID."""
import json
import re
import sys
import textwrap
from pathlib import Path
from unittest.mock import MagicMock

import numpy as np
import pandas as pd
import rdflib
from sklearn.linear_model import LinearRegression

root = Path("online_news_popularity_prediction_crispdm")
cells = json.loads(next(root.glob("*.ipynb")).read_bytes())["cells"]
def block(i):
    return textwrap.dedent("".join(cells[i]["source"]).split("# >>> YOUR CODE >>>")[1].split("# <<< YOUR CODE <<<")[0])

# Synthetic data only, including an exact linear relation on log scale.
from tempfile import TemporaryDirectory
with TemporaryDirectory() as temp:
    def frame(x):
        return pd.DataFrame(dict(x=x, shares=10.0**(1+x),
                                 data_channel_is_a=x%2, data_channel_is_b=1-x%2))
    feature_data = frame(np.arange(20)/1 % 4)
    feature_data["log_shares"] = np.log10(feature_data.shares)
    test_data = frame(np.array([0,1,2,3]))
    predictor_columns = ["x"]
    development_days = pd.Series(range(40,20,-1))
    s = MagicMock()
    REPOSITORY = CODE_LICENSE = ""
    TRACE_DIR = Path(temp)
    Iri = exec_iri = t_value = t_str = engineer_features = lambda x: x
    t_block = display = lambda *a: None
    try:
        exec(block(25).replace("final_test = False","final_test = True"))
    except ValueError as e:
        assert "Select" in str(e)
    else:
        raise AssertionError("Test gate failed")
    exec(block(25).replace("final_test = False","final_test = True").replace("selected_estimator = None","selected_estimator = LinearRegression()"))
    final_test = False
    try:
        exec(block(28))
    except RuntimeError as error:
        assert "Training state" in str(error)
    else:
        raise AssertionError("Stale split accepted")
    final_test = True
    test_data["shares"] *= 1.1
    exec(block(28))
    # Synthetic outcomes are 10% above 10, 100, 1000 and 10000.
    assert len(train) == 20
    np.testing.assert_allclose(predictions["Selected"], [10, 100, 1000, 10000])
    assert np.isclose(summary.loc["Selected","MAE"], np.mean([1,10,100,1000]))
    a = scores(np.array([10.,20.,30.]), np.array([5.,40.,30.]))
    assert a["shareWithinFactor2"] == 100 and np.isclose(a["shareOfOverPredictions"],100/3)
    assert a["medianAbsolutePercentageError"] == 50
    print("Synthetic gate, refit, inversion and metric checks passed")

folder = root/"provenance"/sys.argv[1]
bundle = folder/"execution_bundle.ttl"
g = rdflib.Graph().parse(bundle)
for trace in folder.glob("*.trace.ttl"):
    rdflib.Graph().parse(trace)
assert not re.search(r'"[-.0-9]+[Ee][+-]?\d+"\^\^xsd:decimal',bundle.read_text(encoding="utf8"))
def count(key):
    return sum(str(p).endswith(key) for _,p,_ in g)
for prop in ["evaluatedAgainst","measuredValue","meetsSuccessCriteria"]:
    assert count(prop)==7, prop
assert count("gitCommit") and count("codeRepository") >= 7 and count("license") >= 7
data = pd.read_csv(folder/"scores.csv")
assert count("/RMSE") == len(data)
for name, rows in data.groupby("model"):
    all_rows = rows[rows.channel=="ALL"].iloc[0]
    parts = rows[rows.channel!="ALL"]
    assert len(parts)==7 and parts.n.sum()==all_rows.n
    assert np.isclose(np.average(parts.RMSE**2,weights=parts.n),all_rows.RMSE**2)
    assert np.isclose(100*parts.medianLogError.max()/all_rows.medianLogError,all_rows.channelErrorRatio)
print(len(g),"triples, 7 linked results and subgroup aggregates verified")

