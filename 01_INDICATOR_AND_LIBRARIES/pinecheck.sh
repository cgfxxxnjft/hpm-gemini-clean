#!/usr/bin/env bash
# Compile a Pine Script file against TradingView's public Pine translator and
# print any compiler errors/warnings. Exit 1 when errors are reported.
set -uo pipefail

FILE="${1:?usage: pinecheck.sh <file.pine>}"

RESPONSE=$(curl -sS --max-time 120 -X POST \
  'https://pine-facade.tradingview.com/pine-facade/translate_light/?user_name=anonymous' \
  -H 'Origin: https://www.tradingview.com' \
  -H 'Referer: https://www.tradingview.com/' \
  -H 'User-Agent: Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36' \
  --data-urlencode "source@$FILE")

printf '%s' "$RESPONSE" | python3 -c '
import json, sys

raw = sys.stdin.read()
try:
    payload = json.loads(raw)
except json.JSONDecodeError:
    print("NON-JSON RESPONSE:\n" + raw[:2000])
    sys.exit(2)

if not payload.get("success"):
    print("TRANSLATE FAILED:\n" + json.dumps(payload, indent=2)[:4000])
    sys.exit(2)

result = payload.get("result", {})


def render(entry):
    message = entry.get("message", "")
    for key, value in (entry.get("ctx") or {}).items():
        message = message.replace("{%s}" % key, str(value))
    start = entry.get("start") or {}
    return "  line %s col %s [%s] %s" % (
        start.get("line", "?"), start.get("column", "?"), entry.get("code", "?"), message,
    )


errors = result.get("errors2") or []
warnings = result.get("warnings2") or []

for label, entries in (("WARNINGS", warnings), ("ERRORS", errors)):
    if entries:
        print("%s (%d):" % (label, len(entries)))
        for entry in entries:
            print(render(entry))

if not errors:
    print("COMPILE OK: 0 errors, %d warnings" % len(warnings))
sys.exit(1 if errors else 0)
'
