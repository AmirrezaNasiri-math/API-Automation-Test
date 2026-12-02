#!/usr/bin/env bash
set -euo pipefail
perf_root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
profile="${1:-baseline}"
case "$profile" in
    baseline|load|stress|spike|soak|mixed) ;;
    *) echo "Unknown profile: $profile"; exit 1 ;;
esac
source "$perf_root/scripts/java_env.sh"
if [[ -n "${JMETER_HOME:-}" && -x "$JMETER_HOME/bin/jmeter" ]]; then
    jmeter_command="$JMETER_HOME/bin/jmeter"
elif command -v jmeter >/dev/null 2>&1; then
    jmeter_command="$(command -v jmeter)"
else
    jmeter_command="$HOME/Downloads/apache-jmeter-5.6.3/bin/jmeter"
fi
if [[ ! -x "$jmeter_command" ]]; then
    echo "Set JMETER_HOME to the extracted JMeter folder."
    exit 1
fi
# Open only; the user starts a test explicitly. Do not use GUI for full load.
exec "$jmeter_command" -t "$perf_root/plans/$profile.jmx" \
    "-Jperf.root=$perf_root" -j "$perf_root/jmeter.log"
