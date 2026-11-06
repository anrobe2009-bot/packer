#!/bin/sh
# Einziger Testeingang: kein Fenster, keine Sprachausgabe, keine Downloads.
set -eu
cd "$(dirname "$0")/.."
export QT_QPA_PLATFORM=offscreen
export CWB_STILL=1
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$(pwd)/.."
export XDG_CACHE_HOME="$(pwd)/.testlauf/cache"
export XDG_CONFIG_HOME="$(pwd)/.testlauf/config"
export XDG_RUNTIME_DIR="$(pwd)/.testlauf/runtime"
mkdir -p "$XDG_CACHE_HOME" "$XDG_CONFIG_HOME" "$XDG_RUNTIME_DIR"
chmod 700 "$XDG_RUNTIME_DIR"
exec python3 tools/testlauf.py
