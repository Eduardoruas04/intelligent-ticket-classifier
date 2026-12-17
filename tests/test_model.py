import unittest

from dataset import generate
from train import evaluate, fit, predict, prepare
from triage.domain import LEVELS, TEAMS, normalize, priority
from triage.inference import classify, features, load


class ModelTest(unittest.TestCase):
    def test_data(self):
        data = generate()
        self.assertEqual(len({normalize(r["description"]) for r in data}), 16000)
        self.assertEqual({r["family"] for r in data}, set(range(20)))
        self.assertEqual(normalize("O VPN não usa MFA"), "vpn nao usa mfa")

    def test_matrix(self):
        self.assertEqual([priority(i, j) for i in LEVELS for j in LEVELS],
                         ["Baixa", "Baixa", "Média", "Baixa", "Média", "Alta", "Média", "Alta", "Crítica"])
        with self.assertRaises(ValueError):
            priority("x", "Alto")

    def test_inference(self):
        self.assertEqual(load()["labels"], list(TEAMS))
        self.assertTrue(classify("", "", "Baixo", "Alto")["review"])
        result = classify("Impressora", "Não imprime, fila travada", "Alto", "Alto")
        self.assertEqual(result["category"], "Impressoras")
        self.assertEqual(result["priority"], "Crítica")

    def test_training(self):
        rows = [(features(label), i, 0) for i, label in enumerate(TEAMS)] * 6
        train, held, idf = prepare(rows, rows + [(features("unseen"), 1, 1)])
        self.assertNotIn("unseen", idf)
        for name in ("Dummy", "MultinomialNB", "LinearSVM", "Logistic"):
            metrics = evaluate(predict(fit(train, idf, name, .5), held))
            self.assertEqual(len(metrics["matrix"]), 10)
