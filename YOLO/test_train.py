"""Tests ohne GPU oder installierte Trainingsbibliotheken."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

if __package__:
    from . import train
    from .merge_dataset import merge_dataset
else:
    import train
    from merge_dataset import merge_dataset


class TrainingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.target = self.root / "pet.pt"
        self.target.write_bytes(b"old")
        self.run = self.root / "run"
        self.run.mkdir()

    def test_merge_uses_app_class_names_without_changing_export(self):
        source = self.root / "dataset"
        export = {
            "categories": [{"id": 1, "name": "aluminium-can"}, {"id": 2, "name": "plastic-bottle"}],
            "images": [{"id": 0, "file_name": "sample.jpg"}],
            "annotations": [{"image_id": 0, "category_id": 1}],
        }
        for split in ("train", "valid", "test"):
            folder = source / split
            folder.mkdir(parents=True)
            (folder / "sample.jpg").write_bytes(b"sample")
            (folder / "_annotations.coco.json").write_text(json.dumps(export), encoding="utf-8")
        merge_dataset(source, source / "PET")
        merged = json.loads((source / "PET" / "_annotations.coco.json").read_text(encoding="utf-8"))
        self.assertEqual(merged["categories"], [
            {"id": 1, "name": "aluminum-can"}, {"id": 2, "name": "plastic-bottle"}
        ])
        for split in ("train", "valid", "test"):
            original = (source / split / "_annotations.coco.json").read_text(encoding="utf-8")
            self.assertEqual(json.loads(original), export)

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

    def test_shuffle_independent_of_other_splits(self):
        groups = [list(range(8)), list(range(8, 16))]
        orders = []
        for split in ("train", "val", "test"):
            order = train.shuffled_items(groups, split)
            self.assertEqual(sorted(order), list(range(16)))
            self.assertNotEqual(order, list(range(16)))
            self.assertEqual(order, train.shuffled_items(groups, split))
            self.assertNotIn(order, orders)
            orders.append(order)
        self.assertEqual(groups, [list(range(8)), list(range(8, 16))])

    def test_plate_crop(self):
        bounds = train.plate_bounds(1296, 972)
        self.assertEqual(bounds, (204, 72, 1068, 936))
        self.assertEqual(train.plate_bounds(640, 480), (101, 36, 527, 462))
        with self.assertRaises(ValueError):
            train.plate_bounds(1280, 720)
        self.assertEqual(train.crop_bbox((210, 80, 40, 50), bounds), (6, 8, 40, 50))
        self.assertEqual(train.crop_bbox((194, 80, 20, 50), bounds), (0, 8, 10, 50))
        self.assertEqual(train.crop_bbox((1038, 906, 40, 40), bounds), (834, 834, 30, 30))
        self.assertIsNone(train.crop_bbox((193, 80, 20, 50), bounds))
        self.assertIsNone(train.crop_bbox((0, 0, 10, 10), bounds))

    def test_fixed_split_preserves_series_and_detects_stale_entries(self):
        images = [{"file_name": n} for n in ("a", "b", "c", "d")]
        path = self.root / "split.json"
        manifest = {"train": [["a", "d"]], "val": [["c"]], "test": [["b"]]}
        path.write_text(json.dumps(manifest), encoding="utf-8")
        result = train.load_split(path, images)
        self.assertEqual(result, {"train": [[images[0], images[3]]],
                                  "val": [[images[2]]], "test": [[images[1]]]})
        for group in (["a"], ["a", "b"], ["a", "unknown"], ["a", "d", "b"], []):
            manifest["train"] = [group]
            path.write_text(json.dumps(manifest), encoding="utf-8")
            with self.subTest(group=group), self.assertRaises(ValueError):
                train.load_split(path, images)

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
        for key, value in {"mosaic": 0, "close_mosaic": 0, "degrees": 15, "translate": 0.05,
                           "scale": 0.2, "hsv_h": 0.015, "hsv_s": 0.5, "hsv_v": 0.65}.items():
            self.assertEqual(options[key], value)
        self.assertEqual(validator.val.call_args.kwargs["split"], "test")

    def test_resume_requires_matching_history_and_optimizer(self):
        run = self.root / "runs" / "interrupted"
        folder = run / "train"
        (folder / "weights").mkdir(parents=True)
        (run / "dataset").mkdir()
        data = run / "dataset/data.yaml"
        for path in (data, folder / "weights/last.pt", folder / "weights/best.pt"):
            path.touch()
        (folder / "results.csv").write_text("epoch,time\n46,5084.95\n", encoding="utf-8")
        model = Mock()
        model.ckpt = {"epoch": 45, "optimizer": {"state": True},
                      "train_args": {"epochs": 200, "data": str(data), "save_dir": str(folder)}}
        loader = Mock(return_value=model)
        with patch.object(train, "BASE", self.root):
            self.assertEqual(train.resume_run(run, loader)[2], 46)
            loader.assert_called_once_with(str(folder / "weights/last.pt"))
            start = model.add_callback.call_args.args[1]
            trainer = Mock(start_epoch=46, save_dir=folder, train_time_start=6000)
            start(trainer)
            self.assertAlmostEqual(trainer.train_time_start, 915.05)
            trainer.start_epoch = 0
            with self.assertRaises(RuntimeError):
                start(trainer)
            for epoch, optimizer in ((44, {"state": True}), (45, None)):
                model.ckpt.update(epoch=epoch, optimizer=optimizer)
                with self.assertRaises(ValueError):
                    train.resume_run(run, loader)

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
