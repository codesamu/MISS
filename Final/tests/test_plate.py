"""Aus Final starten mit python -m unittest discover -s tests."""

import unittest
from unittest.mock import Mock

from PIL import Image

from miss_app.config import Config, load_config
from miss_app.core import AMBIGUOUS_MESSAGE, Detection, Workflow
from miss_app.vision import plate_bounds, predict


class PlateTest(unittest.TestCase):
    def setUp(self):
        self.cfg = load_config()
        self.sorter = Mock()
        self.flow = Workflow(self.cfg, self.sorter)

    def observe(self, items):
        for i in range(3):
            self.flow.observe(items, i / 2, i, i / 2)

    def test_crop_and_coordinates(self):
        self.assertEqual(plate_bounds(1296, 972), (204, 72, 1068, 936))
        self.assertEqual(plate_bounds(640, 480), (101, 36, 527, 462))
        with self.assertRaises(ValueError):
            plate_bounds(1280, 720)
        frame = Image.new("RGB", (640, 480))
        frame.putpixel((101, 36), (11, 12, 13))
        detector, box = Mock(), Mock()
        box.cls.item.return_value = 0
        box.conf.item.return_value = 0.91
        coords = Mock()
        coords.tolist.return_value = [59, 84, 379, 324]
        box.xyxy = [coords]
        detector.predict.return_value = [Mock(names={0: "aluminum-can"}, boxes=[box])]
        result = predict(detector, frame, self.cfg)
        crop = detector.predict.call_args.args[0]
        self.assertEqual(crop.size, (426, 426))
        self.assertEqual(crop.getpixel((0, 0)), (11, 12, 13))
        self.assertEqual(detector.predict.call_args.kwargs["conf"], 0.40)
        self.assertEqual(result, [Detection("aluminum-can", 0.91, (.25, .25, .75, .75))])

    def test_thresholds(self):
        self.assertEqual(self.cfg.sort_confidence, 0.85)
        self.assertEqual(self.cfg.presence_confidence, Config().presence_confidence)
        self.assertEqual(self.cfg.sort_confidence, Config().sort_confidence)
        self.observe([Detection("plastic-bottle", 0.849, (.3, .3, .7, .7))])
        self.sorter.start.assert_not_called()

    def test_stable_single_object(self):
        self.observe([Detection("plastic-bottle", 0.85, (.3, .3, .7, .7))])
        self.sorter.start.assert_called_once_with("rf", 1.0)

    def test_ambiguous_can_is_blocked(self):
        self.observe([Detection("plastic-bottle", 0.40, (.3, .3, .7, .7)),
                      Detection("aluminum-can", 0.95, (.3, .3, .7, .7))])
        self.sorter.start.assert_not_called()
        self.assertEqual(self.flow.message, AMBIGUOUS_MESSAGE)

    def test_two_objects_are_blocked(self):
        self.observe([Detection("plastic-bottle", 0.91, (.2, .3, .4, .7)),
                      Detection("aluminum-can", 0.95, (.5, .3, .7, .7))])
        self.sorter.start.assert_not_called()
        self.assertIn("nur einen", self.flow.message)

    def test_outside_sorting_area(self):
        self.observe([Detection("aluminum-can", 0.98, (.17, .3, .4, .7))])
        self.sorter.start.assert_not_called()


if __name__ == "__main__":
    unittest.main()
