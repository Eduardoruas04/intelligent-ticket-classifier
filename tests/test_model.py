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

    def test_corrupt_model_rejected(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch

        load.cache_clear()
        self.addCleanup(load.cache_clear)
        with TemporaryDirectory() as folder, patch("triage.inference.ROOT", Path(folder)):
            Path(folder, "model.json").write_text("{}")
            Path(folder, "model.sha256").write_text("0" * 64)
            with self.assertRaisesRegex(ValueError, "Modelo corrompido"):
                load()

    def test_training_artifacts(self):
        import hashlib
        import io
        import json
        from contextlib import redirect_stdout
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch

        import train

        samples = [dict(title=label, description=label, category=label, family=family)
                   for family in range(20) for label in TEAMS]
        with TemporaryDirectory() as folder:
            root = Path(folder)
            with patch.object(train, "ROOT", root), patch.object(train, "generate", return_value=samples):
                with redirect_stdout(io.StringIO()):
                    train.train()
            metrics = json.loads((root / "metrics.json").read_text())
            self.assertEqual(metrics["sizes"], [140, 30, 30])
            digest = hashlib.sha256((root / "model.json").read_bytes()).hexdigest()
            self.assertEqual(digest, (root / "model.sha256").read_text().strip())
