#!/usr/bin/env bash
# Virtueller Bildschirm für Chrome, denn Raspberry Pi OS Lite hat keinen Desktop.
#   bildschirm.sh xvnc     startet den Bildschirm (Dienst contentpipeline-bildschirm)
#   bildschirm.sh chrome   startet Fensterverwaltung und Chrome darauf (Dienst contentpipeline-chrome)
# Zu sehen ist er nur per SSH-Tunnel (pi/README.md). Er öffnet keinen Netzwerkport: Der Zugang ist
# eine Socket-Datei, die nur dieser Benutzer lesen darf.
set -euo pipefail
state="$HOME/.local/state/contentpipeline"
export DISPLAY=:10 XAUTHORITY="$state/xauth"

case "${1:-}" in
  xvnc)
    umask 077
    mkdir -p "$state"
    rm -f "$XAUTHORITY" "$state/vnc.sock"
    xauth -q add "$DISPLAY" . "$(mcookie)"
    exec Xtigervnc "$DISPLAY" -auth "$XAUTHORITY" -geometry 1440x900 -depth 24 -nolisten tcp \
      -rfbport -1 -rfbunixpath "$state/vnc.sock" -rfbunixmode 0600 \
      -SecurityTypes None -AlwaysShared -desktop Contentpipeline
    ;;
  chrome)
    for _ in $(seq 20); do xdpyinfo >/dev/null 2>&1 && break; sleep 0.5; done
    openbox &
    # basic: sonst fragt Chrome nach dem Passwort eines Schlüsselbunds, den es hier nicht gibt
    exec "${CHROME_BIN:-google-chrome-stable}" --password-store=basic --no-first-run --start-maximized
    ;;
  *) echo "Aufruf: bildschirm.sh xvnc|chrome" >&2; exit 2 ;;
esac
