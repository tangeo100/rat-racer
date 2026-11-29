"""Raspberry Pi drivers. Hardware libraries are imported lazily."""
import threading, time
from . import config as C
from .state import Detection

class Motors:
    def __init__(self):
        from gpiozero import Motor
        self.left = Motor(*C.LEFT_MOTOR)
        self.right = Motor(*C.RIGHT_MOTOR)

    def drive(self, left, right):
        self.left.value, self.right.value = left, right

    def stop(self):
        self.left.stop(); self.right.stop()

class Sonar:
    def __init__(self):
        from gpiozero import DistanceSensor
        self.s = DistanceSensor(echo=C.SONAR_ECHO, trigger=C.SONAR_TRIG,
                                max_distance=C.SONAR_MAX_M, queue_len=3)

    def read(self):
        """Return the sonar distance, scaled into the configured maximum range."""
        return self.s.distance * C.SONAR_MAX_M

class NapeSensor:
    """Latches a press, so a short one between control steps isn't missed.
    The callback also stops the motors right away."""
    def __init__(self, on_press):
        from gpiozero import Button
        self.hit = threading.Event()
        self.on_press = on_press
        self.button = Button(C.NAPE_PIN, hold_time=C.NAPE_HOLD_S)
        self.button.when_held = self._held

    def _held(self):
        """Latch the catch event and immediately stop both motors."""
        self.hit.set()
        self.on_press()

    def is_pressed(self):
        return self.button.is_pressed

    def reset(self):
        self.hit.clear()

    def caught(self):
        return self.hit.is_set()

    def close(self):
        self.button.close()

class Dispenser:
    def __init__(self):
        from gpiozero import AngularServo
        lo, hi = sorted((C.SERVO_CLOSED_DEG, C.SERVO_OPEN_DEG))
        self.servo = AngularServo(C.SERVO_PIN, min_angle=lo, max_angle=hi,
                                  initial_angle=C.SERVO_CLOSED_DEG)
        time.sleep(0.5)
        self.servo.detach()  # no holding signal: less jitter and force

    def release(self):
        """Open the dispenser briefly, then close and detach the servo."""
        try:
            self.servo.angle = C.SERVO_OPEN_DEG
            time.sleep(C.HATCH_OPEN_S)
        finally:
            self.servo.angle = C.SERVO_CLOSED_DEG
            time.sleep(0.5)
            self.servo.detach()

    def close(self):
        self.servo.close()

class CatCamera:
    def __init__(self):
        from picamera2 import Picamera2
        from ultralytics import YOLO
        self.model = YOLO(C.DETECTOR_MODEL)
        self.cam = Picamera2()
        # picamera2 "RGB888" arrays are in BGR order, which YOLO expects
        self.cam.configure(self.cam.create_preview_configuration(
            main={"size": C.CAMERA_SIZE, "format": "RGB888"}))
        self.cam.start()

    def detect(self):
        """Capture a frame and report the largest detected cat box as normalized observation data."""
        frame = self.cam.capture_array()
        res = self.model.predict(frame, imgsz=320, conf=C.CONFIDENCE,
                                 classes=[C.CAT_CLASS_ID], verbose=False)[0]
        if len(res.boxes) == 0:
            return None, frame
        box = max(res.boxes, key=lambda b: float(b.conf))
        x1, y1, x2, y2 = box.xyxy[0].tolist()
        h, w = frame.shape[:2]
        return Detection((x1 + x2) / w - 1.0, min((y2 - y1) / h, 1.0)), frame

    def close(self):
        self.cam.stop()
