#!/usr/bin/env bash
# Control script for the Bedrock budget proxy (127.0.0.1:8787). Usage: proxyctl.sh start|stop|restart|status
# Rebuilt 2026-12-06. The proxy is stdlib-only Python; its log is logs/proxy.log, its ledger state/budget_ledger.jsonl.
set -u
DIR="$(cd "$(dirname "$0")" && pwd)"
PY=/usr/bin/python3
URL=http://127.0.0.1:8787/v1/budget
PIDF="$DIR/state/proxy.pid"

up() { curl -s -m 3 "$URL" >/dev/null 2>&1; }
pid() { ss -Hltnp 'sport = :8787' 2>/dev/null | grep -oP 'pid=\K[0-9]+' | head -1; }  # setsid forks, so find the PID by port

status() {
  if up; then echo "proxy: UP (pid $(pid))"; curl -s -m 3 "$URL"; echo
  else echo "proxy: DOWN"; return 1; fi
}

start() {
  if up; then echo "proxy already running"; status; return 0; fi
  mkdir -p "$DIR/logs" "$DIR/state"
  setsid nohup "$PY" "$DIR/bedrock_proxy.py" >> "$DIR/logs/proxy.log" 2>&1 < /dev/null &
  for _ in $(seq 1 30); do up && break; sleep 0.5; done
  pid > "$PIDF"
  status || { echo "start failed; last log lines:"; tail -n 20 "$DIR/logs/proxy.log"; return 1; }
}

stop() {
  P=$(pid); [ -n "$P" ] && kill "$P"
  for _ in $(seq 1 20); do up || break; sleep 0.5; done
  rm -f "$PIDF"
  up && { echo "proxy still answering on 8787"; return 1; } || echo "proxy stopped"
}

case "${1:-status}" in
  start) start ;;
  stop) stop ;;
  restart) stop; start ;;
  status) status ;;
  *) echo "usage: $0 start|stop|restart|status"; exit 2 ;;
esac
