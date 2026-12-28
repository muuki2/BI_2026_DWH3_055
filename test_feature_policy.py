"""Offline notebook integration test. Synthetic rows only, never open the news CSV."""
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import tempfile

import numpy as np
import pandas as pd
from rdflib import Graph, Namespace, RDF

ROOT = Path(__file__).resolve().parent / "online_news_popularity_prediction_crispdm"


def test_policy():
    cells = json.loads(next(ROOT.glob("*.ipynb")).read_bytes())["cells"]
    code = {i: "".join(c["source"]) for i, c in enumerate(cells) if c["cell_type"] == "code"}
    assert "final_test = False" in code[25]
    catalogue = pd.read_csv(ROOT/"attributes.csv", keep_default_na=False)
    assert catalogue.shape == (79, 8) and catalogue.attribute.is_unique
    assert catalogue.ne("").all().all()
    names = catalogue.query("origin == 'original'").attribute.tolist()
    assert len(names) == 61
    rng = np.random.default_rng(55)
    size = 700
    frame = pd.DataFrame(rng.random((size, len(names))), columns=names)
    frame["url"] = [f"https://example.invalid/{i}" for i in range(size)]
    frame["timedelta"] = np.arange(size)+40
    frame["shares"] = rng.integers(100, 9000, size)
    frame["n_tokens_content"] = rng.integers(10, 2000, size)
    frame["num_hrefs"] = np.arange(size)%10
    frame["num_self_hrefs"] = frame.num_hrefs // 2
    frame.loc[::3,"kw_min_min"] = -1
    for prefix, count in (("data_channel_is_", 7), ("weekday_is_", 7)):
        for j, key in enumerate(frame.filter(regex="^"+prefix)):
            frame[key] = (np.arange(size)%count == j).astype(int)
    frame["is_weekend"] = frame.weekday_is_saturday + frame.weekday_is_sunday
    old = Path.cwd()
    env = os.environ.copy()
    with tempfile.TemporaryDirectory() as tmp:
        try:
            os.chdir(tmp)
            os.environ.update(BEAM_TRIPLESTORE="off", MPLBACKEND="Agg")
            shutil.copy(ROOT/"attributes.csv", "attributes.csv")
            frame.to_csv("fixture.csv",index=False)
            ns = dict(display=lambda *args: None, online_news_csv=Path("fixture.csv"),
                      digest=hashlib.sha256(Path("fixture.csv").read_bytes()).hexdigest())
            with contextlib.redirect_stdout(io.StringIO()):
                for i in (5,7,10,15,17,20,22,25,28,31,34):
                    exec(compile(code[i],f"cell-{i}","exec"), ns)
            assert ns["partition"] == "validation"
            X = ns["X_train"]
            assert X.shape[1] == 48
            assert not any(k.startswith(("LDA_", "kw_", "self_reference_")) for k in X)
            assert not set(X) & {"shares","log_shares","url","timedelta","keyword_statistics_missing"}
            assert (X.num_hrefs==0).any()
            assert (X.loc[X.num_hrefs==0, "self_link_ratio"]==0).all()
            np.testing.assert_allclose(X.self_link_ratio*X.num_hrefs, X.num_self_hrefs)
            np.testing.assert_allclose(X.title_content_ratio, X.n_tokens_title/X.n_tokens_content)
            np.testing.assert_allclose(X.media_count, X.num_imgs + X.num_videos)
            np.testing.assert_allclose(X.media_per_100_words, 100*X.media_count/X.n_tokens_content)
            np.testing.assert_allclose(X.links_per_100_words, 100*X.num_hrefs/X.n_tokens_content)
            np.testing.assert_allclose(X.sentiment_intensity, X.global_sentiment_polarity.abs())
            assert ns["clean_data"].keyword_statistics_missing.equals(ns["clean_data"].kw_min_min_missing)
            clean = ns["clean_data"].copy()
            clean[["LDA_%02d"%j for j in range(5)]] = 0
            clean["shares"] = 1
            rebuilt = ns["engineer_features"](clean)[list(X)]
            pd.testing.assert_frame_equal(X, rebuilt.loc[ns["older"]])
            graph = Graph().parse(ns["TRACE_DIR"]/"execution_bundle.ttl")
            R, SC, CR = [Namespace(ns["PREFIXES"][k]) for k in ("res","sc","cr")]
            assert int(next(graph.objects(None,R.predictorCount)))==48
            for entity, count in (("rawData",61),("featureData",77)):
                fields = set(graph.objects(R[f"exec_{ns['RUN_ID']}_{entity}_records"], CR.field))
                assert len(fields)==count
                for field in fields:
                    for pred in (SC.description,SC.unitText,R.logicalType,R.preprocessing,R.role,R.leakageRisk):
                        assert graph.value(field,pred), (field,pred)
            studies = set(graph.objects(None,R.benchmark))
            assert len(studies)==4
            assert {str(graph.value(x, R.task)) for x in studies} == {"regression","classification"}
            assert all(graph.value(x, SC.url) and graph.value(x, SC.value) for x in studies)
            plan = Graph().parse(next(ROOT.glob("online*.ttl")))
            risks = set(graph.objects(None,R.monitoredRisk))
            assert len(risks)==3 and all((r,RDF.type,None) in plan for r in risks)
            assert (next(graph.objects(None,R.businessCriterion)), RDF.type, None) in plan
            assert set(graph.objects(None,R.attributeDictionarySHA256)).pop().toPython() == hashlib.sha256(Path("attributes.csv").read_bytes()).hexdigest()
        finally:
            os.chdir(old)
            os.environ.clear()
            os.environ.update(env)
    print("Synthetic validation passed: 79 definitions, 48 predictors, 138 annotated fields, 4 benchmarks and 3 risks.")


if __name__ == "__main__":
    test_policy()
