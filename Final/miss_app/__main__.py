"""Start the standalone Raspberry Pi application."""

import argparse
import os
from pathlib import Path
import signal
import sys

from .config import DEFAULT_CONFIG, load_config


def stop(signum, frame):
    raise KeyboardInterrupt


def main():
    parser = argparse.ArgumentParser(description="MISS – Sortieranlage")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--check-servos", action="store_true", help="Kippbefehle ohne GPIO und ohne Bewegung anzeigen")
    modes.add_argument("--check-model", action="store_true", help="Modell ohne Hardware auf der CPU prüfen")
    modes.add_argument("--check", action="store_true", help="Modell und Pi-Schnittstellen ohne Bewegung prüfen")
    modes.add_argument("--dry-run", action="store_true", help="Livebetrieb mit gesperrten Servos")
    args = parser.parse_args()
    signal.signal(signal.SIGTERM, stop)
    os.environ["YOLO_OFFLINE"] = "true"
    os.environ["YOLO_AUTOINSTALL"] = "false"
    os.environ.setdefault("MPLBACKEND", "Agg")
    try:
        from .servos import describe_tilt
        config = load_config(args.config)
        print(f"Konfiguration: {args.config.resolve()}", flush=True)
        describe_tilt(config)
        if args.check_servos:
            print("Nur Sollwerte. Keine GPIOs geöffnet.")
            return 0
        from .hardware import check_pi, load_detector, run_hardware
        if args.check or args.check_model:
            load_detector(config)
            if args.check:
                check_pi()
            return 0
        run_hardware(config, dry_run=args.dry_run)
    except KeyboardInterrupt:
        print("MISS beendet.")
        return 0
    except Exception as exc:
        print(f"MISS konnte nicht ausgeführt werden: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
