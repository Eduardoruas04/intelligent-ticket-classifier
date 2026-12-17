"""Benchmark linear reproduzível, sem dependências binárias."""
import hashlib
import json
import math
import time
from collections import Counter
from random import Random

from dataset import generate
from triage.domain import TEAMS
from triage.inference import ROOT, features, probabilities, scores, vector

LABELS = list(TEAMS)
N = len(LABELS)
PARAMS = {"Dummy": [0.], "Logistic": [.2, .6], "MultinomialNB": [.05, .5], "LinearSVM": [.04, .15]}


def prepare(rows: list, held: list) -> tuple:
    freq: Counter = Counter()
    for counts, _, _ in rows:
        freq.update(counts.keys())
    idf = {k: 1+math.log((1+len(rows))/(1+n)) for k, n in freq.items() if n >= 5}

    def transform(items: list) -> list:
        return [(vector(x, idf), y) for x, y, _ in items]
    return transform(rows), transform(held), idf


def fit(rows: list, idf: dict, name: str, rate: float) -> dict:
    """SGD multinomial ou hinge multiclasse, NB suavizado e maioria."""
    weights = {key: [0.]*N for key in idf}
    counts = Counter(y for _, y in rows)
    bias = [0.]*N
    model = dict(weights=weights, bias=bias, idf=idf, algorithm=name, labels=LABELS)
    if name == "Dummy":
        bias[counts.most_common(1)[0][0]] = 1.
    elif name == "MultinomialNB":
        totals = [rate*len(idf)]*N
        for x, y in rows:
            for key, value in x.items():
                weights[key][y] += value
                totals[y] += value
        for w in weights.values():
            for i in range(N):
                w[i] = math.log((w[i]+rate)/totals[i])
                bias[i] = math.log(counts[i]/len(rows))
    else:
        rng = Random(9)
        samples = rows.copy()
        for epoch in range(3):
            rng.shuffle(samples)
            step = rate/(epoch+1)
            for x, y in samples:
                raw = scores(model, x)
                if name == "LinearSVM":
                    rival = max((i for i in range(N) if i != y), key=raw.__getitem__)
                    if raw[y]-raw[rival] >= 1:
                        continue
                    for k, v in x.items():
                        weights[k][y] += step*v
                        weights[k][rival] -= step*v
                else:
                    delta = probabilities(raw, 1)
                    delta[y] -= 1
                    for k, v in x.items():
                        w = weights[k]
                        for i in range(N):
                            w[i] -= step*v*delta[i]
    return model


def evaluate(predictions: list) -> dict:
    matrix = [[0]*N for _ in LABELS]
    for raw, y in predictions:
        matrix[y][raw.index(max(raw))] += 1
    report = {}
    for i, label in enumerate(LABELS):
        tp = matrix[i][i]
        support = sum(matrix[i])
        precision = tp/(sum(row[i] for row in matrix) or 1)
        recall = tp/(support or 1)
        report[label] = dict(precision=precision, recall=recall, support=support,
                             f1=2*precision*recall/(precision+recall or 1))
    result = {key: sum(r[key] for r in report.values())/N for key in ("precision", "recall", "f1")}
    return dict(result, accuracy=sum(matrix[i][i] for i in range(N))/len(predictions),
                weighted=sum(r["support"]*r["f1"] for r in report.values())/len(predictions),
                categories=report, matrix=matrix)


def predict(model: dict, data: list) -> list:
    return [(scores(model, x), y) for x, y in data]


def train() -> None:
    samples = [(features(r["title"]+" "+r["description"]), LABELS.index(r["category"]), r["family"])
               for r in generate()]
    pool = [s for s in samples if s[2] < 14]
    validation = [s for s in samples if 14 <= s[2] < 17]
    test = [s for s in samples if s[2] >= 17]
    cv: dict = {(name, p): [] for name in PARAMS for p in PARAMS[name]}
    for fold in range(3):
        train_x, held, idf = prepare([s for s in pool if s[2]%3 != fold],
                                     [s for s in pool if s[2]%3 == fold])
        for key in cv:
            cv[key].append(evaluate(predict(fit(train_x, idf, *key), held))["f1"])
            print(fold, key, cv[key][-1], flush=True)
    train_x, held, idf = prepare(pool, validation)
    comparison = {}
    best: dict = {}
    for name, params in PARAMS.items():
        param = max(params, key=lambda p: sum(cv[name, p]))
        model = fit(train_x, idf, name, param)
        results = evaluate(predict(model, held))
        comparison[name] = dict(f1=results["f1"], parameter=param, folds=cv[name, param])
        if not best or results["f1"] > comparison[best["algorithm"]]["f1"]:
            best = model
    val = predict(best, held)
    temp = min([.08, .15, .25, .4, .6, .8, 1., 1.5, 2., 3.],
               key=lambda t: -sum(math.log(max(probabilities(x,t)[y], 1e-15)) for x,y in val))
    checks = [(max(probabilities(x,temp)), x.index(max(x)) == y) for x,y in val]
    threshold = 1.
    for step in range(50, 100):
        accepted = [ok for conf,ok in checks if conf >= step/100]
        if len(accepted) >= 100 and sum(accepted)/len(accepted) >= .97:
            threshold = step/100
            break
    best.update(temperature=temp, threshold=threshold, version="1.0.0")
    payload = json.dumps(best, separators=(",", ":")).encode()
    (ROOT/"model.json").write_bytes(payload)
    (ROOT/"model.sha256").write_text(hashlib.sha256(payload).hexdigest()+"\n")
    start = time.perf_counter()
    predictions = [(scores(best, vector(x,idf)), y) for x,y,_ in test]
    ms = 1000*(time.perf_counter()-start)/len(test)
    result = dict(algorithm=best["algorithm"], comparison=comparison, threshold=threshold,
                  temperature=temp, vector_score_ms=ms, sizes=list(map(len,[pool,validation,test])),
                  test=evaluate(predictions))
    (ROOT/"metrics.json").write_text(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    train()
