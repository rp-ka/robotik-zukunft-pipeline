#!/usr/bin/env bash
# Richtet den Raspberry Pi (OS Lite, 64-bit) als Arbeitsrechner der Pipeline ein. Gerendert wird am PC.
# Beliebig oft wiederholbar. Andere Dienste auf dem Pi bleiben unberührt.
#   bash pi/setup.sh               alles, mit Anmeldungen (per ssh -t)
#   bash pi/setup.sh --ohne-login  nur installieren, Anmeldungen und Dienste später
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
STATE="$HOME/.local/state/contentpipeline"
UNITS=(contentpipeline-bildschirm contentpipeline-chrome contentpipeline-claude)
LOGIN=1
[ "${1:-}" = "--ohne-login" ] && LOGIN=0

step() { printf '\n== %s\n' "$*"; }
die() { printf 'Abbruch: %s\n' "$*" >&2; exit 1; }

step "Gerät prüfen"
[ "$(id -u)" -ne 0 ] || die "bitte als normaler Benutzer starten, nicht mit sudo."
[ "$(dpkg --print-architecture)" = arm64 ] || die "64-bit-System nötig, gefunden: $(dpkg --print-architecture)."
ram_mb=$(awk '/MemTotal/ {print int($2/1024)}' /proc/meminfo)
[ "$ram_mb" -ge 3500 ] || die "Claude Code braucht mindestens 4 GB RAM, der Pi hat ${ram_mb} MB."
echo "64-bit, ${ram_mb} MB RAM, $(df -h --output=avail "$HOME" | tail -1 | tr -d ' ') frei"
mkdir -p "$STATE"

step "Pakete"
sudo apt-get update -q
sudo apt-get install -y -q --no-install-recommends git gh curl ca-certificates ffmpeg python3-venv \
  tigervnc-standalone-server openbox xauth x11-utils xdg-utils dbus-user-session fonts-noto-color-emoji fonts-liberation

step "Python-Umgebung (.venv)"
[ -x "$ROOT/.venv/bin/python" ] || python3 -m venv "$ROOT/.venv"
"$ROOT/.venv/bin/pip" install -q --upgrade pip
"$ROOT/.venv/bin/pip" install -q -r "$ROOT/requirements.txt" -r "$ROOT/pi/requirements.txt"

step "Claude Code"
export PATH="$HOME/.local/bin:$PATH"
command -v claude >/dev/null || curl -fsSL https://claude.ai/install.sh | bash
claude --version

step "Google Chrome"
if ! command -v google-chrome-stable >/dev/null; then
  deb="$(mktemp --suffix=.deb)"
  curl -fsSL -o "$deb" https://dl.google.com/linux/direct/google-chrome-stable_current_arm64.deb
  chmod 644 "$deb"
  sudo apt-get install -y -q "$deb"
  rm -f "$deb"
fi

step "Dienste"
mkdir -p "$HOME/.config/systemd/user"
for unit in "${UNITS[@]}"; do
  sed "s|@ROOT@|$ROOT|g" "$ROOT/pi/$unit.service" > "$HOME/.config/systemd/user/$unit.service"
done
sudo loginctl enable-linger "$USER"        # Dienste laufen auch ohne angemeldeten Benutzer
systemctl --user daemon-reload

if [ "$LOGIN" = 1 ]; then
  step "Anmeldung bei Claude (dasselbe Konto wie in der App)"
  claude auth status >/dev/null 2>&1 || claude auth login

  step "Anmeldung bei GitHub"
  gh auth status >/dev/null 2>&1 || gh auth login --hostname github.com --git-protocol https --web
  gh auth setup-git

  if [ ! -e "$STATE/rc-bestaetigt" ]; then
    step "Fernzugriff einmal bestätigen"
    echo "Beantworte die Fragen (Ordner vertrauen, Remote Control einschalten) mit y."
    echo "Sobald ein Link erscheint, drück Strg+C. Danach übernimmt der Dienst."
    read -r -p "Weiter mit Enter "
    trap ':' INT
    (cd "$ROOT" && claude remote-control --name "Contentpipeline (Pi)" --spawn same-dir) || true
    trap - INT
    echo
    read -r -p "Ist der Link erschienen? (j/n) " answer
    [ "$answer" = j ] || die "bitte die Meldung oben prüfen und das Skript erneut starten."
    touch "$STATE/rc-bestaetigt"
  fi
  systemctl --user enable contentpipeline-claude      # Chrome startet nur bei Bedarf
  systemctl --user restart contentpipeline-claude
  sleep 5
fi

step "Prüfung"
"$ROOT/.venv/bin/python" "$ROOT/pi/check.py" || true
echo
echo "Als Nächstes die Anmeldungen in Chrome: siehe pi/README.md"
