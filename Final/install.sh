#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
if [[ $(uname -m) != aarch64 || $(getconf LONG_BIT) != 64 ]]; then
    echo "MISS benötigt Raspberry Pi OS 64 Bit (ARM64)." >&2
    exit 1
fi
if [[ $EUID == 0 ]]; then
    echo "Bitte als normaler Benutzer mit bash install.sh starten." >&2
    exit 1
fi
packages=(
    python3-venv python3-gpiozero python3-lgpio python3-spidev
    python3-smbus rpicam-apps fonts-dejavu-core libgl1 libglib2.0-0
)
sudo apt-get update
sudo apt-get install -y "${packages[@]}"
python3 -m venv --system-site-packages .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install --only-binary=:all: -r requirements.txt
bash start.sh --check-model
echo "Installation abgeschlossen. Schnittstellen und Kamera mit bash start.sh --check prüfen."
