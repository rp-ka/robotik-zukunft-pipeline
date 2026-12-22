#!/usr/bin/env bash
# Richtet den Raspberry Pi als Arbeitsrechner der Pipeline ein. Beliebig oft wiederholbar.
#   bash pi/setup.sh               alles, mit Anmeldungen (im Terminal des Pi oder per ssh -t)
#   bash pi/setup.sh --ohne-login  nur installieren, Anmeldungen und Dienst später
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
STATE="$HOME/.local/state/contentpipeline"
UNIT=claude-pipeline.service
LOGIN=1
[ "${1:-}" = "--ohne-login" ] && LOGIN=0

step() { printf '\n== %s\n' "$*"; }
die() { printf 'Abbruch: %s\n' "$*" >&2; exit 1; }

step "Gerät prüfen"
[ "$(id -u)" -ne 0 ] || die "bitte als normaler Benutzer starten, nicht mit sudo."
[ "$(dpkg --print-architecture)" = arm64 ] || die "Raspberry Pi OS (64-bit) nötig, gefunden: $(dpkg --print-architecture)."
ram_mb=$(awk '/MemTotal/ {print int($2/1024)}' /proc/meminfo)
[ "$ram_mb" -ge 3500 ] || die "Claude Code braucht mindestens 4 GB RAM, der Pi hat ${ram_mb} MB."
echo "64-bit, ${ram_mb} MB RAM, $(df -h --output=avail "$HOME" | tail -1 | tr -d ' ') frei"
mkdir -p "$STATE"

step "Pakete"
sudo apt-get update -q
sudo apt-get install -y -q git gh curl ca-certificates ffmpeg cabextract fontconfig python3-venv python3-tk

step "Python-Umgebung (.venv)"
[ -x "$ROOT/.venv/bin/python" ] || python3 -m venv "$ROOT/.venv"
"$ROOT/.venv/bin/pip" install -q --upgrade pip
"$ROOT/.venv/bin/pip" install -q -r "$ROOT/requirements.txt" -r "$ROOT/pi/requirements.txt"

step "Schriften"
"$ROOT/.venv/bin/python" "$ROOT/pi/fonts.py"

step "Claude Code"
export PATH="$HOME/.local/bin:$PATH"
command -v claude >/dev/null || curl -fsSL https://claude.ai/install.sh | bash
claude --version

chrome_flag=""
if [ -d /usr/share/wayland-sessions ] || [ -d /usr/share/xsessions ]; then
  step "Google Chrome (für TikTok und Instagram)"
  if ! command -v google-chrome-stable >/dev/null; then
    deb="$(mktemp --suffix=.deb)"
    curl -fsSL -o "$deb" https://dl.google.com/linux/direct/google-chrome-stable_current_arm64.deb
    chmod 644 "$deb"
    sudo apt-get install -y -q "$deb"
    rm -f "$deb"
  fi
  # Startet mit dem Desktop. --password-store=basic: sonst fragt nach jedem Neustart der Schlüsselbund.
  mkdir -p "$HOME/.config/autostart"
  cat > "$HOME/.config/autostart/contentpipeline-chrome.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Chrome (Contentpipeline)
Exec=google-chrome-stable --password-store=basic --no-first-run
EOF
  chrome_flag="--chrome"
else
  echo "Kein Desktop gefunden: Chrome wird ausgelassen. TikTok und Instagram per Browser gehen dann nicht."
fi

step "Dienst $UNIT"
mkdir -p "$HOME/.config/systemd/user"
sed -e "s|@ROOT@|$ROOT|g" -e "s|@CHROME@|$chrome_flag|g" "$ROOT/pi/$UNIT" > "$HOME/.config/systemd/user/$UNIT"
sudo loginctl enable-linger "$USER"        # Dienst läuft auch ohne angemeldeten Benutzer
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
    (cd "$ROOT" && claude remote-control --name "Raspberry Pi" --spawn same-dir) || true
    trap - INT
    echo
    read -r -p "Ist der Link erschienen? (j/n) " answer
    [ "$answer" = j ] || die "bitte die Meldung oben prüfen und das Skript erneut starten."
    touch "$STATE/rc-bestaetigt"
  fi
  systemctl --user enable "$UNIT"
  systemctl --user restart "$UNIT"
  sleep 5
fi

step "Prüfung"
"$ROOT/.venv/bin/python" "$ROOT/pi/check.py" || true
echo
echo "Offene Punkte und die Anmeldungen in Chrome: siehe pi/README.md"
