#!/usr/bin/env bash
# Adds an untested module so coverage drops and the SonarQube quality gate FAILS.
set -e
FAIL_ISSUE="${FAIL_ISSUE:-MAINT-1}"
cd "$(dirname "$0")/.."
cp demo/legacy_report.py.txt app/legacy_report.py
git add app/legacy_report.py
git commit -m "${FAIL_ISSUE}: add legacy report module"
git push
echo "Pushed. Watch Jenkins: the Quality Gate stage should go red."
