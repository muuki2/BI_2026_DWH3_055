"""Independent checks for a baseline validation run. Pass its run ID from the repo root."""
import ast
import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from rdflib import Graph, Namespace, RDF, RDFS, PROV

root = Path("online_news_popularity_prediction_crispdm")
run = sys.argv[1]
folder = root / "provenance" / run
plan = Graph().parse(next(root.glob("online*.ttl")))
graph = Graph().parse(folder / "execution_bundle.ttl")
ns = dict(plan.namespaces())
B, Q, R, BI = [Namespace(ns[k]) for k in ("beam", "qudt", "res", "bi")]
diagram = json.loads(next(Path(".").glob("*.boxology")).read_bytes())
config = diagram["modelData"]["crispDm"]
assert config["group"] == "055"
for role, sid in (("A","12551216"), ("B","12402398")):
    who = R["student_" + role.lower()]
    assert str(config["studentId"+role]) == sid
    for g in (graph, plan):
        assert str(g.value(who, BI.studentId)) == sid
        assert g.value(who, BI.studentRole) == BI["Student"+role]

nodes = {n["key"]:n for n in diagram["nodeDataArray"]}
labels = {str(label).strip().lower():s for s,label in plan.subject_objects(RDFS.label)}
edges = set()
for link in diagram["linkDataArray"]:
    a,b = (nodes[link[k]] for k in ("from","to"))
    if a["type"] in ("Data","Model") or b["type"] in ("Data","Model"):
        x,y = (labels[n["label"].strip().lower()] for n in (a,b))
        edges.add((y,B.use,x) if a["type"] in ("Data","Model") else (x,B.produce,y))
assert edges == {triple for triple in plan if triple[1] in (B.use,B.produce)}
print(len(edges),"pipeline edges and both student IDs/roles verified")

notebook = json.loads(next(root.glob("*.ipynb")).read_bytes())
def source(i):
    return "".join(notebook["cells"][i]["source"])
metrics = next(ast.literal_eval(stmt.value) for stmt in ast.parse(source(10)).body
               if isinstance(stmt,ast.Assign) and getattr(stmt.targets[0],"id","")=="METRICS")
ops = {">=":Q.minInclusive, ">":Q.minExclusive, "<":Q.maxExclusive, "<=":Q.maxInclusive}
cards = [n for n in nodes.values() if n.get("contextType")=="EvaluationMetric"]
assert len(metrics)==len(cards)==8
measured = {}
for card in cards:
    prop = card["props"][0]
    metric = labels[card["label"].lower()]
    key = str(metric).split("/")[-1]
    spec = metrics["res:"+key]
    bounds = [[prop["op"+suffix],float(prop["value"+suffix])] for suffix in ("","2") if "op"+suffix in prop]
    unit = {"%":"PERCENT","":"UNITLESS"}.get(prop["unit"],prop["unit"])
    assert spec["bounds"]==bounds and spec["unit"]=="unit:"+unit
    threshold = plan.value(metric,B.threshold)
    assert str(plan.value(threshold,Q.unit)).endswith("/"+unit)
    assert all(float(plan.value(threshold,ops[op]))==v for op,v in bounds)
    criteria = list(plan.subjects(B.evaluationMetric,metric))
    assert len(criteria)==1 and list(plan.subjects(B.successCriteria,criteria[0]))
    results = list(graph.subjects(B.evaluatedAgainst,criteria[0]))
    if key=="averageSharesUplift":
        assert not results
        continue
    assert len(results)==1
    value = graph.value(results[0],B.measuredValue)
    assert graph.value(value,Q.unit)==plan.value(threshold,Q.unit)
    val = float(graph.value(value,Q.numericValue))
    measured[key] = val
    passed = all({">":val>v,">=":val>=v,"<":val<v,"<=":val<=v}[op] for op,v in bounds)
    assert graph.value(results[0],B.meetsSuccessCriteria).toPython()==passed
print("8 thresholds and 7 measured decisions match drawing, plan and notebook")
for key, roles in {"data_collection":"ab","01_dataIngestion":"a","02_dataExploration":"ab",
                   "03_dataCleaning":"b","04_featureEngineering":"b","05_modelTraining":"b",
                   "06_modelEvaluation":"b","07_resultVisualisation":"b","compile_results":"b"}.items():
    activity = R[f"exec_{run}_{key}"]
    students = set(graph.objects(activity,PROV.wasAssociatedWith)) & {R.student_a,R.student_b}
    assert students == {R["student_"+r] for r in roles},key
    if key=="06_modelEvaluation":
        used = set(graph.objects(activity,PROV.used))
        assert used == {R[f"exec_{run}_{v}"] for v in ("sharesPredictionModel","featureData","cleanData")}
print("All nine responsibility records checked. No test input to validation inference.")

df = pd.read_csv(root/"OnlineNewsPopularity"/"OnlineNewsPopularity.csv",skipinitialspace=True)
assert df.url.is_unique and len(df)==39644
rates = ["n_unique_tokens","n_non_stop_words","n_non_stop_unique_tokens"]
valid = (df[rates].ge(0)&df[rates].le(1)).all(axis=1) & (df.n_tokens_content>0) & (df.timedelta>=30)
df = df[valid]
assert len(df)==37401
# No holdout target access for scoring. Reconstruct cutoffs from day counts alone.
def boundary(days):
    counts = days.value_counts().sort_index(ascending=False).cumsum()
    return counts[counts>int(.8*len(days))].index[0]
cut = boundary(df.timedelta)
dev = df[df.timedelta>cut]
split = boundary(dev.timedelta)
tr = dev[dev.timedelta>split]
va = dev[dev.timedelta<=split]
assert (cut,split,len(tr),len(va))==(156,258,23885,5989)
assert tr.shares.min()>0 and va.shares.min()>0
flags = va.filter(regex="^data_channel_is_")
groups = flags.idxmax(axis=1).str[16:].where(flags.sum(axis=1)>0,"other")
constants = {"Log mean":np.exp(np.log(tr.shares).mean()),"Median":tr.shares.median(),"Raw mean":tr.shares.mean()}
scores = pd.read_csv(folder/"scores.csv")
assert len(scores)==24 and not scores.duplicated(["model","channel"]).any()
baseline = scores.query("model == 'Log mean' and channel == 'ALL'").iloc[0]
for k,v in measured.items():
    if k in baseline.index:
        np.testing.assert_allclose(v,baseline[k],atol=1e-12)
    elif k=="dataQualityScore":
        assert v==100 and int(next(graph.objects(None,R.qualityDenominator)))==len(df)
    elif k=="predictionTimePerArticle":
        assert v>0 and np.isclose(v, float(next(graph.objects(None,R.warmMeanMilliseconds))))
    else:
        raise AssertionError(k)
for row in scores.itertuples():
    y = va.shares if row.channel=="ALL" else va.shares[groups==row.channel]
    c = constants[row.model]
    assert len(y)==row.n
    e = np.log10(c/y)
    values = [abs(y-c).mean(),np.sqrt(((y-c)**2).mean()),np.sqrt((e**2).mean()),
              abs(e).median(),e.mean(),1-(e**2).sum()/((len(y)-1)*np.log10(y).var()),
              abs(1-c/y).median()*100,(y<c).mean()*100,y.between(c/2,2*c).mean()*100]
    np.testing.assert_allclose(values,row[4:13],atol=1e-10,rtol=1e-10)
print("Independent day split and 216 score checks passed")

