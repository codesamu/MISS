"""YOLO26n ohne vortrainierte Gewichte auf den MISS-Aufnahmen trainieren."""

import argparse
import hashlib
import json
import random
import re
import shutil
import tempfile
import time
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent
SOURCE = BASE / "dataset" / "PET"
ARCHITECTURE = "yolo26n.yaml"
SEED = 42
GAP_SECONDS = 12
PATIENCE = 30

# Feste Kamera über der Sortierplatte. Keine Collagen aus mehreren Platten.
AUGMENTATION = {
    "mosaic": 0.0,
    "close_mosaic": 0,
    "degrees": 15.0,
    "translate": 0.05,
    "scale": 0.20,
    "hsv_h": 0.015,
    "hsv_s": 0.50,
    "hsv_v": 0.65,
}


def capture_time(image):
    match = re.search(r"muell_(\d{8}_\d{6}_\d{3})(?!\d)", image["file_name"])
    if not match:
        raise ValueError(f"Aufnahmezeit fehlt im Dateinamen: {image['file_name']}")
    return datetime.strptime(match[1], "%Y%m%d_%H%M%S_%f")


def split_series(images, annotations, class_ids):
    """Ganze Zeitserien zuteilen und die Anzahl der Bilder pro Klasse ausgleichen."""
    groups = []
    previous = None
    for image in sorted(images, key=lambda x: (capture_time(x), x["id"])):
        current = capture_time(image)
        if previous is None or (current - previous).total_seconds() > GAP_SECONDS:
            groups.append([])
        groups[-1].append(image)
        previous = current

    counts = []
    for group in groups:
        count = Counter(total=len(group))
        for image in group:
            boxes = annotations[image["id"]]
            count.update({box["category_id"] for box in boxes})
            count["empty"] += not boxes
            count["multiple"] += len(boxes) > 1
        counts.append(count)
    if any(sum(c[key] > 0 for c in counts) < 3 for key in class_ids):
        raise ValueError("Jede Klasse muss in mindestens drei getrennten Aufnahmeserien vorkommen.")

    # Feste Zufallssuche über ganze Serien. Jedes Bild zählt pro Klasse nur einmal.
    totals = sum(counts, Counter())
    rng = random.Random(SEED)
    order = list(range(len(groups)))
    best, best_score = None, float("inf")
    for _ in range(5000):
        rng.shuffle(order)
        candidate = {"train": [], "val": [], "test": []}
        stats = {part: Counter() for part in candidate}
        for idx in order:
            part = "train"
            for holdout in ("val", "test"):
                # Ab 9 % kann auch eine knapp unter dem Ziel liegende Menge gewinnen.
                if stats[holdout]["total"] < len(images) * 0.09:
                    part = holdout
                    break
            candidate[part].append(idx)
            stats[part].update(counts[idx])
        if any(not c[key] for c in stats.values() for key in class_ids):
            continue
        score = 0
        for part in ("val", "test"):
            for key, total in totals.items():
                weight = 4 if key == "total" else 0.1 if key in ("empty", "multiple") else 1
                score += weight * (stats[part][key] / total - 0.1) ** 2
        if score < best_score:
            best, best_score = candidate, score
    if best is None:
        raise ValueError("Keine Aufteilung mit allen Klassen gefunden. Aufnahmeserien prüfen.")
    return {part: [groups[i] for i in sorted(indices)] for part, indices in best.items()}


def backup_model(path):
    if not path.exists():
        return None
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    backup = path.parent / "backups" / f"pet_{digest[:12]}.pt"
    backup.parent.mkdir(exist_ok=True)
    if not backup.exists():
        shutil.copy2(path, backup)
    if hashlib.sha256(backup.read_bytes()).hexdigest() != digest:
        raise OSError(f"Sicherung fehlerhaft: {backup}")
    return backup


def load_split(path, images):
    """Bewahrt die ursprünglichen Serien auch nach dem Entfernen einzelner Bilder."""
    manifest = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(manifest, dict) or set(manifest) != {"train", "val", "test"}:
        raise ValueError(f"{path} muss train, val und test enthalten.")
    by_name = {image["file_name"]: image for image in images}
    assigned = []
    for groups in manifest.values():
        if not isinstance(groups, list) or not groups:
            raise ValueError(f"Leere oder ungültige Teilmenge in {path}")
        for group in groups:
            if not isinstance(group, list) or not group or not all(isinstance(n, str) for n in group):
                raise ValueError(f"Ungültige Aufnahmeserie in {path}")
            assigned.extend(group)
    if (len(by_name) != len(images) or len(assigned) != len(images)
            or set(assigned) != set(by_name)):
        raise ValueError(f"{path} muss jedes COCO-Bild genau einmal enthalten. Bitte Zuordnung prüfen.")
    return {part: [[by_name[name] for name in group] for group in groups]
            for part, groups in manifest.items()}


def prepare_data():
    coco = json.loads((SOURCE / "_annotations.coco.json").read_text(encoding="utf-8"))
    used_ids = {annotation["category_id"] for annotation in coco["annotations"]}
    categories = sorted(
        (category for category in coco["categories"] if category["id"] in used_ids),
        key=lambda category: category["id"],
    )
    class_ids = {category["id"]: index for index, category in enumerate(categories)}
    names = {index: category["name"].strip() for index, category in enumerate(categories)}
    if not names or used_ids != set(class_ids):
        raise ValueError("Keine gueltigen Klassen oder unbekannte Kategorie in den Markierungen.")
    images = sorted(coco["images"], key=lambda img: img["id"])
    if len(images) < 10:
        raise ValueError("Mindestens 10 Bilder für die Aufteilung erforderlich.")
    for img in images:
        if not (SOURCE / img["file_name"]).is_file():
            raise FileNotFoundError(SOURCE / img["file_name"])

    annotations = defaultdict(list)
    image_ids = {image["id"] for image in images}
    if len(image_ids) != len(images):
        raise ValueError("Doppelte Bild-ID im COCO-Datensatz.")
    for annotation in coco["annotations"]:
        if annotation["image_id"] not in image_ids:
            raise ValueError(f"Markierung ohne Bild: {annotation['id']}")
        annotations[annotation["image_id"]].append(annotation)

    split_file = SOURCE / "split.json"
    if split_file.exists():
        splits = load_split(split_file, images)
        print(f"Feste Aufteilung: {split_file}")
    else:
        splits = split_series(images, annotations, class_ids)

    # Jeder Aufruf bekommt einen eigenen Ordner. Originaldaten bleiben erhalten.
    (BASE / "runs").mkdir(exist_ok=True)
    run = Path(tempfile.mkdtemp(prefix="pet_", dir=BASE / "runs"))
    dataset = run / "dataset"
    manifest = {}
    for split, groups in splits.items():
        items = [image for group in groups for image in group]
        manifest[split] = [[img["file_name"] for img in group] for group in groups]
        image_dir = dataset / "images" / split
        label_dir = dataset / "labels" / split
        image_dir.mkdir(parents=True)
        label_dir.mkdir(parents=True)
        for img in items:
            source = SOURCE / img["file_name"]
            # Bild-ID als Dateiname verhindert Namenskollisionen.
            shutil.copy2(source, image_dir / f"{img['id']}{source.suffix}")
            labels = []
            for annotation in annotations[img["id"]]:
                x, y, w, h = annotation["bbox"]
                width, height = img["width"], img["height"]
                # COCO: linke obere Ecke; YOLO: normierter Mittelpunkt.
                labels.append(
                    f"{class_ids[annotation['category_id']]} "
                    f"{(x + w / 2) / width:.6f} {(y + h / 2) / height:.6f} "
                    f"{w / width:.6f} {h / height:.6f}"
                )
            (label_dir / f"{img['id']}.txt").write_text(
                "\n".join(labels), encoding="utf-8"
            )
        print(f"{split}: {len(items)} Bilder, {len(groups)} Serien")

    (run / "split.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    data_yaml = dataset / "data.yaml"
    data_yaml.write_text(
        f"path: {json.dumps(dataset.as_posix())}\n"
        "train: images/train\nval: images/val\ntest: images/test\n"
        "names:\n" + "".join(f"  {index}: {json.dumps(name)}\n" for index, name in names.items()),
        encoding="utf-8",
    )
    print(f"Daten: {data_yaml}")
    print(f"Klassen: {names}")
    return run, data_yaml, names


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--epochs", type=int, default=200)
    parser.add_argument("--device", help="z. B. 0 für die erste GPU oder cpu")
    parser.add_argument("--no-export", action="store_true", help="Das App-Modell unverändert lassen")
    parser.add_argument("--split-only", action="store_true", help="Nur Daten vorbereiten")
    args = parser.parse_args()
    if args.epochs < 1:
        parser.error("--epochs muss mindestens 1 sein")

    if not args.split_only:
        import ultralytics
        from ultralytics import YOLO

    run, data_yaml, names = prepare_data()
    if args.split_only:
        return

    target = BASE / "pet.pt"
    if not args.no_export:
        print("Sicherung vor dem Training:", backup_model(target))
    started = time.perf_counter()
    model = YOLO(ARCHITECTURE)
    # Auch der CUDA-Selbsttest von AMP würde sonst ein fremdes Modell laden.
    model.train(
        data=str(data_yaml), epochs=args.epochs, imgsz=640, batch=8,
        pretrained=False, resume=False, amp=False, patience=PATIENCE,
        workers=0, seed=SEED, project=str(run), name="train", device=args.device,
        **AUGMENTATION,
    )
    best = Path(model.trainer.best)
    validation = dict(model.metrics.results_dict)
    test = YOLO(str(best)).val(
        data=str(data_yaml), split="test", workers=0, device=args.device,
        project=str(run), name="test",
    )
    export = "Kein Export (--no-export)"
    if not args.no_export:
        backup = backup_model(target)
        staging = run / "pet.tmp"
        shutil.copy2(best, staging)
        staging.replace(target)
        export = f"{target} (Sicherung des Vorgängers: {backup})"
    report = [
        "# Trainingsbericht Smartbin\n",
        f"- Ultralytics-Version: {ultralytics.__version__}",
        f"- Architektur: {ARCHITECTURE} (YOLO26n)",
        "- Neu initialisiert ohne vortrainierte Gewichte (pretrained=False, resume=False, amp=False)",
        "- Aufgabe: Objekterkennung",
        "- Klassen: " + ", ".join(f"{index} = {name}" for index, name in names.items()),
        f"- Maximal {args.epochs} Epochen, Early Stopping nach {PATIENCE} Epochen ohne Verbesserung",
        f"- Bildgroesse: 640, Batch: 8, Workers: 0, Seed: {SEED}, Gerät: {model.trainer.device}",
        "- Bildaugmentation im Training mit " + ", ".join(f"{k}={v}" for k, v in AUGMENTATION.items()),
        "- Aufteilung nach Aufnahmeserien, genaue Bildzuordnung in split.json",
        f"- Laufzeit inklusive Test: {(time.perf_counter() - started) / 60:.1f} Minuten",
        f"- Dataset-Konfiguration: {data_yaml}",
        f"- Bestes Modell dieses Laufs: {best}",
        f"- Modellkopie: {export}\n",
        "## Bilder pro Teilmenge\n",
    ]
    for split in ("train", "val", "test"):
        count = len(list((data_yaml.parent / "images" / split).iterdir()))
        report.append(f"- {split}: {count}")
    for title, metrics in (("Validierung", validation), ("Test", test.results_dict)):
        report.extend([f"\n## {title}\n", "| Metrik | Wert |", "| --- | ---: |"])
        report.extend(f"| {key} | {float(value):.4f} |" for key, value in metrics.items())
    report.extend([
        "\n## Detaildateien\n",
        "- `train/args.yaml`: alle tatsaechlich verwendeten Trainingseinstellungen",
        "- `train/results.csv`: Metriken und Verluste pro abgeschlossener Epoche",
        "- `train/results.png`: Verlauf des Trainings",
        "- `train/`: weitere Diagramme und Beispielbilder der Validierung",
        "- `test/`: Diagramme und Beispielbilder der Testauswertung",
        "\nErklaerungen und Grenzen der Auswertung stehen in `YOLO/README.md`.",
    ])
    (run / "bericht.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    print(f"Fertig! Bestes Modell: {best}")
    print(f"Trainingsbericht: {run / 'bericht.md'}")


if __name__ == "__main__":
    main()
