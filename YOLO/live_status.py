"""Lokale Live-Anzeige für einen MISS-Lauf. Liest nur Protokoll und Messwerte."""

import csv
import re
import time
import tkinter as tk
from pathlib import Path


RUNS = Path(__file__).resolve().parent / "runs"
GREEN, BLUE, WHITE, MUTED = "#49e5ac", "#73b9ff", "#f0f5fc", "#a4b5c9"
BG, PANEL = "#0e1725", "#172536"
METRICS = (
    ("mAP50", "metrics/mAP50(B)"),
    ("mAP50–95", "metrics/mAP50-95(B)"),
    ("Precision", "metrics/precision(B)"),
    ("Recall", "metrics/recall(B)"),
)


def tail(path):
    with path.open("rb") as stream:
        stream.seek(max(0, path.stat().st_size - 65536))
        return stream.read().decode("utf-8", errors="replace")


def read_progress(log):
    text = tail(log)
    matches = re.findall(r"(\d+)/(\d+)\s+[\d.]+G[^\r\n]*?\d+%[^\r\n]*?\b(\d+)/(\d+)", text)
    return tuple(map(int, matches[-1])) if matches else None


def read_results(run):
    path = run / "train/results.csv"
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as file:
        return [row for row in csv.DictReader(file) if all(row.get(key) for _, key in METRICS)]


def duration(seconds):
    minutes = round(seconds / 60)
    return f"{minutes // 60} h {minutes % 60:02} min" if minutes >= 60 else f"{minutes} min"


def main():
    log = max(RUNS.glob("scratch_*.log"), key=lambda p: p.stat().st_mtime)
    with log.open(encoding="utf-8") as file:
        run = next(Path(line[7:].strip()).parent.parent for line in file if line.startswith("Daten: "))
    window = tk.Tk()
    window.configure(bg=BG)
    window.title("MISS  ·  YOLO26n  |  Trainingsfortschritt")
    window.geometry("760x528")
    window.minsize(700, 500)
    canvas = tk.Canvas(window, bg=BG, highlightthickness=0)
    canvas.pack(fill="both", expand=True)
    pin = tk.BooleanVar()
    toggle = tk.Checkbutton(window, text="Im Vordergrund", variable=pin, bg=BG, fg=MUTED,
                            selectcolor=PANEL, activebackground=BG, activeforeground=WHITE,
                            font=("Segoe UI", -13), command=lambda: window.attributes("-topmost", pin.get()))
    toggle.place(relx=1, x=-25, y=19, anchor="ne")

    def label(x, y, text, size=14, color=WHITE, bold=False, anchor="w"):
        canvas.create_text(x, y, text=text, fill=color, anchor=anchor,
                           font=("Segoe UI", -size, "bold" if bold else "normal"))

    def rect(x, y, right, bottom, color):
        canvas.create_rectangle(x, y, right, bottom, fill=color, outline="")

    def render():
        w, h = canvas.winfo_width(), canvas.winfo_height()
        rows = read_results(run)
        done = int(rows[-1]["epoch"]) if rows else 0
        progress = read_progress(log)
        epoch, limit, batch, total = progress or (done, 200, 0, 1)
        complete = (run / "bericht.md").exists()
        error = log.with_suffix(".err")
        failed = error.exists() and "Traceback (most recent call last)" in tail(error)
        stalled = time.time() - log.stat().st_mtime > 120
        status = "Training" if batch < total else "Validierung"
        color = GREEN
        if complete:
            status, epoch, batch = "Abgeschlossen", done, total
        elif failed or stalled:
            status, color = ("Fehler" if failed else "Keine neuen Daten"), "#ffaf76"
        elif (run / "test").exists():
            status = "Testauswertung"
        elif done == limit or "EarlyStopping:" in tail(log):
            status = "Abschlussprüfung"
        elif not progress:
            status = "Vorbereitung"

        canvas.delete("all")
        label(28, 31, "MISS   /   YOLO26n", 16, WHITE, True)
        label(219, 31, f"●  {status}", 14, color, True)
        label(28, 82, f"Epoche {epoch} von {limit}", 28, WHITE, True)
        if progress and not complete:
            label(w-28, 86, f"Batch {batch} / {total}     {batch / total:.0%}", 16, MUTED, anchor="e")
        rect(28, 113, w-28, 120, "#29394c")
        rect(28, 113, 28+(w-56)*batch/total, 120, color)
        info = "Warte auf erste Validierung"
        if done:
            info = f"Validierung nach Epoche {done}"
        label(28, 150, info, 14, MUTED)
        if done and not (complete or failed or stalled):
            seconds = float(rows[-1]["time"]) / done * (limit - max(done, epoch-1+batch/total))
            label(w-28, 150, f"Bis Epoche {limit} ca. {duration(max(0, seconds))}", 14, MUTED, anchor="e")
        for i, (name, key) in enumerate(METRICS):
            x = 28+i*(w-44)/4
            rect(x, 172, x+(w-44)/4-12, 251, PANEL)
            label(x+15, 194, name, 14, MUTED)
            value = f"{float(rows[-1][key])*100:.2f} %".replace(".", ",") if rows else "–"
            label(x+15, 226, value, 23, [GREEN, BLUE, WHITE, WHITE][i], True)
        label(28, 279, "Verlauf der Validierung", 15, WHITE, True)
        label(w-238, 279, "●  mAP50", 14, GREEN)
        label(w-136, 279, "●  mAP50–95", 14, BLUE)
        bottom = h-78
        for frac in (0, 0.5, 1):
            y = bottom-frac*(bottom-310)
            label(28, y, f"{frac:.0%}", 12, MUTED)
            rect(72, y, w-28, y+1, "#29394c")
        for (_, key), line_color in zip(METRICS, (GREEN, BLUE)):
            points = [(72+i*(w-100)/max(1, len(rows)-1), bottom-float(row[key])*(bottom-310))
                      for i, row in enumerate(rows)]
            if len(points) > 1:
                canvas.create_line(points, fill=line_color, width=2)
            if points:
                x, y = points[-1]
                canvas.create_oval(x-3, y-3, x+3, y+3, fill=line_color, outline="")
        label(72, bottom+16, "1", 12, MUTED)
        if done > 1:
            label(w-28, bottom+16, str(done), 12, MUTED, anchor="e")
        footer = "Vorzeitiges Ende nach 30 Epochen ohne Verbesserung"
        if complete:
            footer = f"Bericht unter runs/{run.name}/bericht.md"
        elif failed:
            footer = f"Siehe runs/{error.name}"
        label(28, h-23, footer, 13, MUTED)
        label(w-28, h-23, "Log  " + time.strftime("%H:%M:%S", time.localtime(log.stat().st_mtime)),
              13, MUTED, anchor="e")
        window.title(f"MISS   ·   {status}   |   Epoche {epoch}/{limit}   ·   {batch/total:.0%}")

    def update():
        try:
            render()
        except (OSError, ValueError, csv.Error):
            window.title("MISS  ·  Messwerte werden aktualisiert")
        window.after(1000, update)

    window.after(100, update)
    window.mainloop()


if __name__ == "__main__":
    main()
