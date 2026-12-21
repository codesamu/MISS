from contextlib import ExitStack
import sys
import unittest
from unittest.mock import Mock, call, patch

from miss_app.config import Config, load_config
from miss_app.core import Detection, State, Workflow
from miss_app.hardware import open_tilt_servo
from miss_app.servos import TimedSorter


BOX = (.32, .3, .56, .65)
CAN = Detection("aluminum-can", .91, BOX)
WEAK = Detection("aluminum-can", .83, BOX)


class ApprovalTests(unittest.TestCase):
    def setUp(self):
        self.sorter = Mock()
        self.flow = Workflow(Config(), self.sorter)

    def test_slow_inference_does_not_expire_between_results(self):
        # At 1.4 s per frame the previous capture is 2.8 s old when the
        # next result arrives. Each new detection itself is still fresh.
        for i in range(3):
            capture = i * 1.4
            now = capture + 1.4
            self.flow.tick(now)
            self.flow.observe([CAN], capture, i, now)
            if i < 2:
                self.flow.tick(now + 1.3)
                self.assertIsNotNone(self.flow.stability_progress(now + 1.3))
                self.sorter.start.assert_not_called()
        self.sorter.start.assert_called_once_with("lf", now)

    def test_confidence_dips_pause_but_never_confirm(self):
        for i, item in enumerate([CAN, WEAK, CAN, WEAK]):
            self.flow.observe([item], i * .55, i, i * .55)
            self.sorter.start.assert_not_called()
        self.assertAlmostEqual(self.flow.stability_progress(1.7), 2 / 3)
        self.flow.observe([CAN], 2.2, 4, 2.2)
        self.sorter.start.assert_called_once_with("lf", 2.2)

    def test_interruption_requires_new_confirmation(self):
        for interruption in ([], [WEAK], [Detection("aluminum-can", .77, BOX)],
                             [CAN, WEAK], [Detection("plastic-bottle", .95, BOX)],
                             [Detection("aluminum-can", .93, (.5, .4, .75, .7))]):
            with self.subTest(interruption=interruption):
                flow = Workflow(Config(), self.sorter)
                for i, detections in enumerate(([CAN], [CAN], [WEAK], interruption, [CAN])):
                    flow.observe(detections, i, i, i)
                self.sorter.start.assert_not_called()

    def test_stale_frames_duplicates_and_gaps_are_not_hits(self):
        self.flow.observe([CAN], 0, 1, .2)
        self.flow.observe([CAN], .6, 2, .8)
        self.flow.observe([CAN], 1.2, 2, 1.4)
        self.flow.observe([CAN], 1.2, 3, 3.8)
        self.assertIsNone(self.flow.stability_progress(3.8))
        self.flow.observe([CAN], 4, 4, 4.1)
        self.flow.observe([CAN], 5, 5, 5.1)
        self.flow.tick(7.7)
        self.assertIsNone(self.flow.stability_progress(7.7))
        self.flow.observe([CAN], 7.8, 6, 8)
        self.sorter.start.assert_not_called()

    def test_slow_camera_does_not_repeat_until_cleared(self):
        self.sorter.busy = False
        for i in range(3):
            self.flow.observe([CAN], i, i, i + 1)
        self.flow.tick(4)
        self.assertEqual(self.flow.state, State.FEEDBACK)
        self.flow.vote(True, 5)
        for i in range(6, 10):
            self.flow.observe([CAN], i, i, i + 1)
        self.assertEqual(self.sorter.start.call_count, 1)
        for i in range(10, 15):
            self.flow.observe([] if i < 12 else [CAN], i, i, i + 1)
        self.assertEqual(self.sorter.start.call_count, 2)


class RecordingServo:
    def __init__(self, axis):
        self.axis = axis
        self.detach = axis.detach

    def set_value(self, value):
        self.axis(value)

    value = property(fset=set_value)


class ServoTests(unittest.TestCase):
    def setUp(self):
        self.axes = Mock()
        self.sorter = TimedSorter(RecordingServo(self.axes.h), RecordingServo(self.axes.v), Config())

    def test_no_idle_pulses_and_detach_after_settling(self):
        self.sorter.update(10)
        self.assertEqual(self.axes.mock_calls, [])
        self.sorter.start("lf", 10)
        for now in (10.5, 11, 12, 14, 15, 16.4):
            self.sorter.update(now)
        self.assertTrue(self.sorter.busy)
        self.assertEqual(self.axes.mock_calls, [
            call.h(1), call.v(-0.01), call.v(0), call.h(0)])
        self.sorter.update(16.5)
        self.assertFalse(self.sorter.busy)
        self.assertEqual(self.axes.mock_calls[-2:], [call.v.detach(), call.h.detach()])
        self.axes.reset_mock()
        self.sorter.update(100)
        self.assertEqual(self.axes.mock_calls, [])
        self.sorter.start("rf", 101)
        self.sorter.update(102)
        self.axes.h.assert_called_once_with(-1)

    def test_only_rotation_until_delay_passes_for_every_direction(self):
        for route, turn, tilt in (
            ("rf", call.h(-1), call.v(-0.01)), ("lf", call.h(1), call.v(-0.01)),
            ("rb", call.h(1), call.v(0.01)), ("lb", call.h(-1), call.v(0.01)),
        ):
            with self.subTest(route=route):
                axes = Mock()
                sorter = TimedSorter(RecordingServo(axes.h), RecordingServo(axes.v), load_config())
                sorter.start(route, 0)
                self.assertEqual(axes.mock_calls, [turn])
                sorter.update(1.499)
                self.assertEqual(axes.mock_calls, [turn])
                sorter.update(1.5)
                self.assertEqual(axes.mock_calls, [turn, tilt])

    def test_delayed_tick_cannot_skip_tilt_or_leveling(self):
        self.sorter.start("lf", 0)
        self.sorter.update(8)
        self.sorter.update(9.69)
        self.assertEqual(self.axes.mock_calls, [call.h(1), call.v(-0.01)])
        self.sorter.update(10)
        self.sorter.update(10.69)
        self.assertEqual(self.axes.mock_calls, [call.h(1), call.v(-0.01), call.v(0)])
        self.sorter.update(11)
        self.axes.h.assert_called_with(0)

    def test_only_tilt_uses_configured_fraction(self):
        self.sorter.config.tilt_fraction = 0.35
        self.sorter.start("lf", 0)
        self.sorter.update(1.5)
        self.assertEqual(self.axes.mock_calls, [call.h(1), call.v(-0.35)])
        for invalid in (0, -0.5, 1.1, True, None, float("nan")):
            with self.assertRaises(ValueError):
                Config(tilt_fraction=invalid)

    def test_cancel_stops_pulses_and_discards_later_steps(self):
        self.sorter.start("rf", 0)
        self.axes.reset_mock()
        self.sorter.cancel()
        self.sorter.update(100)
        self.assertEqual(self.axes.mock_calls, [call.v.detach(), call.h.detach()])
        self.assertFalse(self.sorter.busy)

    def test_both_outputs_released_on_start_failure(self):
        self.axes.h.side_effect = RuntimeError("GPIO")
        with self.assertRaises(RuntimeError):
            self.sorter.start("rf", 0)
        self.assertFalse(self.sorter.busy)
        self.axes.v.detach.assert_called_once()
        self.axes.h.detach.assert_called_once()


class TiltDriverTests(unittest.TestCase):
    def setUp(self):
        self.driver = Mock()
        self.driver.gpiochip_open.return_value = 7
        self.driver.gpio_claim_output.return_value = 0
        self.driver.tx_servo.return_value = 1
        module = patch.dict(sys.modules, {"lgpio": self.driver})
        module.start()
        self.addCleanup(module.stop)

    def test_tilt_and_neutral_are_distinct_on_the_actual_driver_path(self):
        config = load_config()
        for route in config.routes.values():
            with self.subTest(route=route), ExitStack() as resources:
                self.driver.reset_mock()
                tilt = open_tilt_servo(resources, config)
                self.driver.gpio_claim_output.assert_called_once_with(7, 20, 0)
                sorter = TimedSorter(Mock(), tilt, config)
                sorter.start(route, 0)
                sorter.update(1.499)
                self.driver.tx_servo.assert_not_called()
                for now in (1.5, 3.3, 4.1, 5.7):
                    sorter.update(now)
                self.assertEqual(self.driver.tx_servo.call_args_list, [
                    call(7, 20, 1495, 50), call(7, 20, 1500, 50), call(7, 20, 0, 50)])
                self.assertFalse(sorter.busy)
            self.driver.gpio_free.assert_called_once_with(7, 20)
            self.driver.gpiochip_close.assert_called_once_with(7)

    def test_rejects_full_travel_and_releases_on_abort(self):
        with ExitStack() as resources:
            tilt = open_tilt_servo(resources, load_config())
            for value in (-1, 1, -.011, .011, float("nan")):
                with self.assertRaises(ValueError):
                    tilt.value = value
            self.driver.tx_servo.assert_not_called()
            tilt.value = -.01
        self.assertEqual(self.driver.tx_servo.call_args_list, [
            call(7, 20, 1495, 50), call(7, 20, 0, 50)])

    def test_claim_failure_never_sends_pulses(self):
        self.driver.gpio_claim_output.return_value = -1
        with self.assertRaises(RuntimeError), ExitStack() as resources:
            open_tilt_servo(resources, load_config())
        self.driver.tx_servo.assert_not_called()
        self.driver.gpiochip_close.assert_called_once_with(7)
