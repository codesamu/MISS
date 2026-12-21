"""Windows nach einem erfolgreich abgeschlossenen MISS-Training herunterfahren."""

import argparse
import os
import subprocess
import time
from pathlib import Path

import psutil


BASE = Path(__file__).resolve().parent


def successful(run, exit_code):
    report = run / "bericht.md"
    best = run / "train/weights/best.pt"
    if exit_code != 0 or not report.is_file() or not best.is_file() or best.stat().st_size == 0:
        return False
    text = report.read_text(encoding="utf-8")
    return "## Test\n" in text and "## Detaildateien" in text and str(best) in text


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pid", type=int)
    parser.add_argument("run", type=Path)
    args = parser.parse_args()
    run = args.run.resolve(strict=True)
    process = psutil.Process(args.pid)
    if run.parent != BASE / "runs" or not (run / "train/args.yaml").is_file():
        parser.error("Kein MISS-Trainingslauf.")
    if not any((Path(process.cwd()) / arg).resolve() == BASE / "train.py"
               for arg in process.cmdline()[1:] if Path(arg).name == "train.py"):
        parser.error("Die PID gehoert nicht zu train.py.")
    if (run / "bericht.md").exists() or run.stat().st_ctime < process.create_time() - 2:
        parser.error("Der Lauf ist bereits abgeschlossen oder aelter als der Prozess.")

    print(f"Aktiv: PID {process.pid}, Lauf {run.name}, Waechter-PID {os.getpid()}", flush=True)
    code = process.wait()
    if not successful(run, code):
        print(f"Kein erfolgreicher Abschluss (Exitcode {code}). PC bleibt an.")
        return
    print("Test und Bericht fertig. Herunterfahren in 60 Sekunden.", flush=True)
    time.sleep(60)
    # Kein /f und kein positiver Windows-Timeout: Apps koennen das Ausschalten blockieren.
    shutdown = Path(os.environ["SystemRoot"]) / "System32/shutdown.exe"
    subprocess.run([str(shutdown), "/s", "/t", "0"], check=True)


if __name__ == "__main__":
    main()
