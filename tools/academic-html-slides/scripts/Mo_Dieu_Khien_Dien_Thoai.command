#!/bin/zsh
cd "$(dirname "$0")" || exit 1

echo "========================================================"
echo "  MO TRUNG TAM DIEU KHIEN SLIDE BANG DIEN THOAI"
echo "  (Nhan Ctrl + C hoac dong cua so nay de tat server)"
echo "========================================================"
echo ""

# Giai phong cong 8799 neu co phien remote_server.py cu dang chay
OLD_PIDS=$(lsof -ti :8799 2>/dev/null)
if [ -n "$OLD_PIDS" ]; then
  for pid in $OLD_PIDS; do
    if ps -p "$pid" -o command= 2>/dev/null | grep -q "remote_server.py"; then
      kill "$pid" 2>/dev/null
    fi
  done
  sleep 0.4
fi

PY_BIN="/usr/bin/python3"
if [ ! -x "$PY_BIN" ]; then
  PY_BIN="python3"
fi

"$PY_BIN" remote_server.py --open
