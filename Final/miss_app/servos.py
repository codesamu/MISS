"""Non-blocking version of the project's two-servo movement sequence."""

from .config import DIRECTIONS


class TimedSorter:
    def __init__(self, horizontal, vertical, config, on_complete=lambda: None):
        self.horizontal, self.vertical = horizontal, vertical
        self.config, self.on_complete = config, on_complete
        self.busy = False
        self._steps = []
        self._due = 0
        # Both GPIO Zero servos start with initial_value=None. Leave them idle.

    def _detach(self):
        try:
            self.vertical.detach()
        finally:
            self.horizontal.detach()

    def start(self, direction, now):
        if self.busy:
            raise RuntimeError("Eine Sortierbewegung läuft bereits.")
        h, v = DIRECTIONS[direction]
        settle = self.config.servo_settle_seconds
        rotation = self.config.rotation_seconds
        # Rotate first. The tilt servo stays detached for the entire turn.
        self.busy = True
        try:
            self.horizontal.value = h
        except Exception:
            self.cancel()
            raise
        # GPIO Zero uses 0 for centre and +/-1 for the two end positions.
        tilt = v * self.config.tilt_fraction
        self._steps = [(self.vertical, tilt, settle + self.config.drop_seconds),
                       (self.vertical, 0, settle),
                       (self.horizontal, 0, rotation),
                       (None, 0, 0)]
        self._due = now + rotation

    def update(self, now):
        if not self.busy or now < self._due:
            return
        servo, value, delay = self._steps.pop(0)
        if servo is None:
            self._detach()
            self.busy = False
            self.on_complete()
            return
        servo.value = value
        # A delayed UI tick must not compress physical servo settling times.
        self._due = now + delay

    def cancel(self):
        self.busy = False
        self._steps.clear()
        self._detach()

    def close(self):
        try:
            self.cancel()
        finally:
            try:
                self.vertical.close()
            finally:
                self.horizontal.close()
