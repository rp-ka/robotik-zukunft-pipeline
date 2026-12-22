#!/usr/bin/env bash
# Gegenstück zu umzug.py, läuft auf dem Pi: baut aus der Übertragung den Arbeitsordner auf.
set -euo pipefail
stage="$(cd "$(dirname "$0")" && pwd)"
repo="$(dirname "$stage")/robotik-zukunft-pipeline"
command -v git >/dev/null || { echo "git wird installiert"; sudo -n apt-get install -y -q git || {
  echo "Bitte auf dem Pi einmal 'sudo apt install git' ausführen und erneut starten." >&2; exit 1; }; }

if [ ! -d "$repo/.git" ]; then
  git init -q -b main "$repo"
  git -C "$repo" remote add origin https://github.com/rp-ka/robotik-zukunft-pipeline.git
fi
cd "$repo"
git fetch -q "$stage/repo.bundle" '+refs/heads/*:refs/pc/*'
if ! git rev-parse -q --verify HEAD >/dev/null; then      # erster (oder abgebrochener) Umzug
  git fetch -q "$stage/repo.bundle" '+refs/remotes/origin/*:refs/remotes/origin/*'
  git checkout -q -B main refs/remotes/origin/main
  git branch -q --set-upstream-to=origin/main main
fi
if [ -d "$stage/dateien" ]; then
  mkdir -p "$repo/secrets" && chmod 700 "$repo/secrets"
  cp -a --update "$stage/dateien/." "$repo/"     # --update: Neueres auf dem Pi bleibt
fi
rm -rf "$stage"
echo "Arbeitsordner: $repo ($(git log -1 --format='%h %s'))"
