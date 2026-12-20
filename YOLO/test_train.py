"""Tests ohne GPU oder installierte Trainingsbibliotheken."""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

if __package__:
    from . import train
else:
    import train


class TrainingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.target = self.root / "pet.pt"
        self.target.write_bytes(b"old")
        self.run = self.root / "run"
        self.run.mkdir()

    def test_series(self):
        images = []
        annotations = {}
        for minute in range(10):
            for second in (0, 5, 15):
                idx = len(images)
                name = f"train_muell_20260901_15{minute:02}{second:02}_123_jpg.rf.x.jpg"
                images.append({"file_name": name, "id": idx})
                annotations[idx] = [] if second == 0 else [{"category_id": 1 if second == 5 else 2}]
        splits = train.split_series(images, annotations, [1, 2])
        self.assertEqual(splits, train.split_series(images[::-1], annotations, [1, 2]))
        self.assertEqual(set(splits), {"train", "val", "test"})
        found = []
        for groups in splits.values():
            self.assertTrue(groups)
            for group in groups:
                self.assertEqual(len(group), 3)
                self.assertEqual(len({train.capture_time(x).minute for x in group}), 1)
                found.extend(x["id"] for x in group)
        self.assertEqual(sorted(found), list(range(len(images))))
        with self.assertRaises(ValueError):
            train.split_series(images[:6], annotations, [1, 2])
        with self.assertRaises(ValueError):
            train.capture_time({"file_name": "unknown.jpg"})

    def simulate(self, *args, fail_test=False):
        data = self.run / "data.yaml"
        for part in ("train", "val", "test"):
            (self.run / "images" / part).mkdir(parents=True)
        best = self.run / "best.pt"
        best.write_bytes(b"new")
        library = Mock()
        library.__version__ = "test"
        model, validator = Mock(), Mock()
        library.YOLO.side_effect = [model, validator]
        model.trainer.best = best
        model.metrics.results_dict = {"val": 0.5}
        validator.val.return_value.results_dict = {"test": 0.4}
        if fail_test:
            validator.val.side_effect = RuntimeError("Test fehlgeschlagen")
        prepared = (self.run, data, {0: "aluminum-can", 1: "plastic-bottle"})
        with patch.object(train, "BASE", self.root), patch.object(train, "prepare_data", return_value=prepared), \
                patch.dict(sys.modules, {"ultralytics": library}), patch.object(sys, "argv", ["train.py", *args]):
            train.main()
        self.assertEqual([call.args[0] for call in library.YOLO.call_args_list], ["yolo26n.yaml", str(best)])
        options = model.train.call_args.kwargs
        for key in ("pretrained", "resume", "amp"):
            self.assertIs(options[key], False)
        self.assertEqual((options["epochs"], options["patience"]), (200, 30))
        self.assertEqual(validator.val.call_args.kwargs["split"], "test")

    def test_scratch_and_backup(self):
        self.simulate()
        self.assertEqual(self.target.read_bytes(), b"new")
        self.assertEqual([p.read_bytes() for p in (self.root / "backups").glob("*.pt")], [b"old"])
        self.assertIn("pretrained=False", (self.run / "bericht.md").read_text(encoding="utf-8"))

    def test_no_export(self):
        self.simulate("--no-export")
        self.assertEqual(self.target.read_bytes(), b"old")

    def test_failed_evaluation_preserves_app_model(self):
        with self.assertRaisesRegex(RuntimeError, "Test fehlgeschlagen"):
            self.simulate(fail_test=True)
        self.assertEqual(self.target.read_bytes(), b"old")


if __name__ == "__main__":
    unittest.main()
