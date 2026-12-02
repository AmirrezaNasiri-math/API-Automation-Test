#!/usr/bin/env bash
set -euo pipefail

perf_root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
profile="${1:-}"

case "$profile" in
    baseline|load|stress|spike|soak|mixed) ;;
    *)
        echo "Usage: bash run.sh baseline|load|stress|spike|soak|mixed [-Jproperty=value ...]"
        exit 1
        ;;
esac
shift

for argument in "$@"; do
    if [[ "$argument" != -J*=* ]]; then
        echo "Only -Jproperty=value overrides are accepted: $argument"
        exit 1
    fi
done

if [[ -n "${JMETER_HOME:-}" && -x "$JMETER_HOME/bin/jmeter" ]]; then
    jmeter_command="$JMETER_HOME/bin/jmeter"
elif command -v jmeter >/dev/null 2>&1; then
    jmeter_command="$(command -v jmeter)"
elif [[ -x "$HOME/Downloads/apache-jmeter-5.6.3/bin/jmeter" ]]; then
    jmeter_command="$HOME/Downloads/apache-jmeter-5.6.3/bin/jmeter"
else
    echo "JMeter was not found. Set JMETER_HOME to your extracted JMeter folder."
    exit 1
fi

command -v python3 >/dev/null || { echo "Python 3 is required for the result summary."; exit 1; }
source "$perf_root/scripts/java_env.sh"
mkdir -p "$perf_root/results"
run_dir="$(mktemp -d "$perf_root/results/$(date +%Y%m%d_%H%M%S)_${profile}_XXXXXX")"
python3 "$perf_root/scripts/prepare_run.py" "$perf_root/plans/$profile.jmx" "$run_dir" "$@"

command_args=(
    -n -t "$run_dir/executed-plan.jmx"
    -l "$run_dir/samples.jtl" -j "$run_dir/jmeter.log"
    -e -o "$run_dir/dashboard"
    "-Jperf.root=$perf_root"
    -Jhost=127.0.0.1 -Jport=8083 -Jprotocol=http
    -Jconnect_timeout=2000 -Jresponse_timeout=5000 -Jthink_ms=250
    -Jjmeter.save.saveservice.output_format=csv
    -Jjmeter.save.saveservice.print_field_names=true
    -Jjmeter.save.saveservice.timestamp_format=ms
    -Jjmeter.save.saveservice.time=true
    -Jjmeter.save.saveservice.label=true
    -Jjmeter.save.saveservice.response_code=true
    -Jjmeter.save.saveservice.response_message=true
    -Jjmeter.save.saveservice.successful=true
    -Jjmeter.save.saveservice.thread_counts=true
    -Jjmeter.save.saveservice.latency=true
    -Jjmeter.save.saveservice.connect_time=true
    -Jjmeter.save.saveservice.bytes=true
    -Jjmeter.save.saveservice.sent_bytes=true
    -Jjmeter.save.saveservice.assertion_results_failure_message=true
    -Jjmeter.save.saveservice.response_data=false
    -Jjmeter.save.saveservice.samplerData=false
    -Jjmeter.save.saveservice.requestHeaders=false
    -Jjmeter.save.saveservice.responseHeaders=false
    -Jhttpclient4.retrycount=0
    "$@"
)

printf '%q ' "$jmeter_command" "${command_args[@]}" > "$run_dir/command.txt"
printf '\n' >> "$run_dir/command.txt"
echo "Profile: $profile"
echo "Results: $run_dir"
echo "Targets in this package are proposed local targets, not a company SLA."

jmeter_status=0
"$jmeter_command" "${command_args[@]}" || jmeter_status=$?

summary_status=0
if [[ -s "$run_dir/samples.jtl" ]]; then
    python3 "$perf_root/scripts/summarize.py" "$run_dir/samples.jtl" "$profile" || summary_status=$?
else
    echo "No samples were saved. Check $run_dir/jmeter.log"
    summary_status=2
fi

echo "Dashboard (if generated): $run_dir/dashboard/index.html"
if [[ "$jmeter_status" -ne 0 ]]; then
    exit "$jmeter_status"
fi
exit "$summary_status"
