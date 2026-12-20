"""Geführte Aufnahme mit der Pi-Kamera und dem MISS-Modell, ohne Display oder GPIO."""

import hashlib
import json
import os
import time
from contextlib import ExitStack
from dataclasses import asdict
from datetime import datetime
from io import BytesIO
from zipfile import ZipFile

from miss_app.config import PROJECT, load_config
from miss_app.core import Workflow, intersection
from miss_app.hardware import load_detector, open_camera
from miss_app.vision import predict


SCENES = (
    ("leer", "Platte leer lassen, Hände aus dem Bild nehmen", None),
    ("dose", "Weiße Monster-Dose mittig in der problematischen Lage auflegen", "aluminum-can"),
    ("dose_gedreht", "Dose um eine Vierteldrehung um die eigene Achse drehen", "aluminum-can"),
    ("flasche", "Dose entfernen und eine Plastikflasche mittig auflegen", "plastic-bottle"),
)


class Probe:
    """Workflow meldet die erste Freigabe über selected. Es gibt keinen Servotreiber."""

    def start(self, direction, now):
        pass


def describe(item, config):
    a, b, c, d = config.plate
    x1, y1, x2, y2 = item.box
    if not intersection(item.box, config.plate):
        position = "außerhalb"
    elif a <= x1 < x2 <= c and b <= y1 < y2 <= d:
        position = "innen"
    else:
        position = "am Rand"
    return f"{config.labels.get(item.label, item.label)} {item.confidence:.1%} ({position})"


def measure(camera, detector, config, name, expected, archive):
    workflow = Workflow(config, Probe())
    samples = []
    start = time.perf_counter()
    # Wait for the scene to settle and discard frames from the previous prompt.
    time.sleep(1)
    for sequence in range(1, 9):
        frame = camera.latest(timeout=3)
        if frame is None or camera.failed() or frame.captured_at < start:
            raise RuntimeError("Kein aktuelles Kamerabild. " + camera.failure_reason())
        image = frame.image.convert("RGB")
        items = predict(detector, image, config)
        now = time.perf_counter()
        workflow.tick(now)
        workflow.observe(items, frame.captured_at, sequence, now)
        print(f"  {sequence}/8  " + (", ".join(describe(d, config) for d in items) or "keine Box"))
        with BytesIO() as data:
            image.save(data, format="PNG")
            filename = f"{name}/{sequence:02}.png"
            archive.writestr(filename, data.getvalue())
        samples.append(dict(file=filename, seconds=frame.captured_at-start, age=now-frame.captured_at,
                            detections=[asdict(d) for d in items], message=workflow.message))
        if workflow.selected is not None:
            break
        time.sleep(max(0, frame.captured_at + 0.3 - time.perf_counter()))
    selected = workflow.selected
    print("  Erste Sortierfreigabe im Test:", config.labels.get(selected, "keine"))
    if selected != expected:
        print("  Abweichung vom Soll:", config.labels.get(expected, "keine Freigabe"))
    return dict(expected=expected, selected=selected, samples=samples)


def main():
    os.environ["YOLO_OFFLINE"] = "true"
    os.environ["YOLO_AUTOINSTALL"] = "false"
    config = load_config()
    detector = load_detector(config)
    out = PROJECT / "data" / datetime.now().strftime("diagnose_%Y%m%d_%H%M%S.zip")
    out.parent.mkdir(exist_ok=True)
    report = dict(config=asdict(config), model_sha256=hashlib.sha256(config.model_path.read_bytes()).hexdigest(),
                  scenes={})
    print("Ohne Servos. Pro Schritt werden bis zu acht Kamerabilder nur lokal gespeichert.")
    with ExitStack() as stack:
        camera = open_camera(stack)
        archive = stack.enter_context(ZipFile(out, "x"))
        for name, prompt, expected in SCENES:
            if input(f"\n{prompt}. Enter = aufnehmen, s = überspringen: ").strip().lower() == "s":
                continue
            report["scenes"][name] = measure(camera, detector, config, name, expected, archive)
        archive.writestr("diagnose.json", json.dumps(report, indent=2, ensure_ascii=False))
    print(f"Gespeichert unter {out}")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("Diagnose beendet.")
