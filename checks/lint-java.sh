#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../backend"
# javac inspects the real Java sources and their test classpath.
bash mvnw -B -ntp -Dmaven.compiler.showWarnings=true -Dmaven.compiler.failOnWarning=true \
    -Dmaven.compiler.showDeprecation=true -Dmaven.compiler.compilerArgument=-Xlint:unchecked clean test-compile
