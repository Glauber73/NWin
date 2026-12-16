#!/usr/bin/env bash
set -uo pipefail
cd "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
PY="${PYTHON:-python3}"
if "$PY" -c 'import PyQt6.QtWidgets' >/dev/null 2>&1; then
  exec "$PY" -m nwin.interface.qt_app "$@"
fi
if "$PY" -c 'import tkinter' >/dev/null 2>&1; then
  echo "[NWin] PyQt6 ausente — usando a GUI Tkinter (fallback)." >&2
  exec "$PY" -m nwin.interface.tk_app "$@"
fi
echo "NWin GUI precisa de PyQt6 (pip install PyQt6) ou Tk (pacote python3-tk)." >&2
exit 3
