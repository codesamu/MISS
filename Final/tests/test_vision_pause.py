import io
import threading
import unittest
from unittest.mock import Mock, patch

from PIL import Image

from miss_app import app
from miss_app.camera import CameraFrame, MjpegCamera
from miss_app.config import Config
from miss_app.core import Detection, State
from miss_app.hardware import InactiveServo
from miss_app.servos import TimedSorter
from miss_app.vision import BackgroundVision, Observation


class VisionPauseTests(unittest.TestCase):
    def test_only_latest_jpeg_is_decoded_on_demand(self):
        camera = MjpegCamera(640, 480, 30, "1296:972:10")
        jpeg = io.BytesIO()
        Image.new("RGB", (4, 3), "white").save(jpeg, "JPEG")
        with patch("miss_app.camera.Image.open", wraps=Image.open) as decode:
            for _ in range(5):
                camera._publish(jpeg.getvalue())
            decode.assert_not_called()
            frame = camera.latest(0)
            self.assertEqual(frame.image.size, (4, 3))
            decode.assert_called_once()
            self.assertIsNone(camera.latest(0))

    def test_worker_waits_and_skips_frames_captured_during_motion(self):
        camera, detector = Mock(), Mock()
        camera.failed.return_value = False
        image = Image.new("RGB", (640, 480))
        camera.latest.side_effect = [CameraFrame(image, t) for t in (1, 4, 5, 6)]
        detector.predict.return_value = [Mock(boxes=[])]
        worker = BackgroundVision(camera, detector, Config())
        self.addCleanup(worker.close)
        worker.start()
        first = worker._queue.get(timeout=2)
        self.assertEqual(first.captured_at, 1)
        self.assertEqual(detector.predict.call_count, 1)
        worker.request_next(after=5)
        second = worker._queue.get(timeout=2)
        self.assertEqual((second.sequence, second.captured_at), (2, 6))
        self.assertEqual(detector.predict.call_count, 2)
        self.assertIsNone(worker.error)
        camera.start.assert_called_once()
        camera.close.assert_not_called()

    def test_close_wakes_idle_worker(self):
        worker = BackgroundVision(Mock(), Mock(), Config())
        worker.camera.latest.return_value = CameraFrame(Image.new("RGB", (4, 3)), 1)
        worker.detector.predict.return_value = [Mock(boxes=[])]
        worker.start()
        worker._queue.get(timeout=2)
        closing = threading.Thread(target=worker.close, daemon=True)
        closing.start()
        closing.join(timeout=2)
        self.assertFalse(closing.is_alive())
        self.assertFalse(worker._thread.is_alive())

    def test_sorting_suspends_requests_and_renders_only_once(self):
        config = Config(rotation_seconds=6)  # exercise a pause beyond the 10 s watchdog
        sorter = TimedSorter(InactiveServo(), InactiveServo(), config)
        can = Detection("aluminum-can", .96, (.3, .3, .6, .7))
        frame = Image.new("RGB", (640, 480))
        clock = Mock()
        now = 0
        clock.perf_counter.side_effect = lambda: now
        vision = Mock(error=None)
        packets = iter([Observation(frame, [can], i, i) for i in range(3)])
        vision.latest.side_effect = lambda: next(packets, None)
        display, touch = Mock(pointer=None), Mock()
        touch.get_touch_xy.return_value = (0, [])
        states = []
        display.set_state.side_effect = lambda state, when: states.append(state)
        writes = []
        display.show_image.side_effect = lambda image: writes.append(states[-1])

        def advance(_):
            nonlocal now
            if states[-1] == State.FEEDBACK or now > 25:
                raise StopIteration
            now += 1

        with patch.object(app, "time", clock), self.assertRaises(StopIteration):
            app.run(display, touch, vision, sorter, config, Mock(), sleep=advance)
        self.assertEqual(states[-1], State.FEEDBACK)
        self.assertGreater(states.count(State.SORTING), 10)
        self.assertEqual(writes.count(State.SORTING), 1)
        self.assertEqual(vision.request_next.call_count, 3)
        vision.request_next.assert_called_with(after=now)
        self.assertFalse(sorter.busy)
