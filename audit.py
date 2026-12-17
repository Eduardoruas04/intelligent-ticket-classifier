"""Verifica o artefato publicado contra o teste isolado."""
import json
import time
from collections import Counter
from pathlib import Path

from dataset import generate
from triage.inference import classify

samples = [r for r in generate() if r["family"] >= 17]
start = time.perf_counter()
results = [classify(r["title"], r["description"], r["impact"], r["urgency"]) for r in samples]
elapsed = time.perf_counter()-start
pairs = [(r["category"], p["category"]) for r,p in zip(samples, results) if not p["review"]]
errors = Counter((r["category"],p["category"]) for r,p in zip(samples,results) if r["category"] != p["category"])
accuracy = 1-sum(errors.values())/len(samples)
assert abs(accuracy-json.loads(Path("triage/metrics.json").read_text())["test"]["accuracy"]) < 1e-9
print(len(samples), len(pairs), sum(a == b for a,b in pairs)/len(pairs), errors.most_common(4), elapsed*1000/len(samples))
