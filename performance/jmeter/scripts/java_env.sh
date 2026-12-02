#!/usr/bin/env bash
# Sourced by run.sh and open_gui.sh. Only this process uses the selected Java.
if [[ -n "${JMETER_JAVA_HOME:-}" ]]; then
    export JAVA_HOME="$JMETER_JAVA_HOME"
elif [[ -x "$perf_root/.runtime/java17/bin/java" ]]; then
    export JAVA_HOME="$perf_root/.runtime/java17"
fi

if [[ -n "${JAVA_HOME:-}" ]]; then
    java_command="$JAVA_HOME/bin/java"
    export PATH="$JAVA_HOME/bin:$PATH"
else
    java_command="$(command -v java || true)"
fi

if [[ ! -x "$java_command" ]]; then
    echo "Java was not found. Use Java 17 for these JMeter 5.6.3 plans."
    exit 1
fi

java_version="$("$java_command" -version 2>&1)"
if [[ "$java_version" != *'version "17.'* ]]; then
    echo "Use Java 17: set JMETER_JAVA_HOME to its folder."
    echo "Java 25 on this computer failed to compile JMeter's bundled Groovy scripts."
    exit 1
fi
