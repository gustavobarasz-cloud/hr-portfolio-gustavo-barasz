#!/usr/bin/env bash
# Rebuilds every clean file from the raw sources, then runs the checks.
# Usage (from the repo root):  bash model/run_all.sh
set -euo pipefail
cd "$(dirname "$0")/.."
for s in 01_platform_snapshot 02_platform_crosswalk 03_platform_reprice 04_addon_generator 05_onet_skills 07_peer_benchmarks_pnl 09_integration_scenarios 10_people_side 06_checks 08_export_site_data; do
  echo "=== $s"
  python3 "model/scripts/$s.py"
done
# The website's scenario modeler must reproduce scenarios A, B and C exactly.
echo "=== site modeler check"
(cd site && node --experimental-strip-types --no-warnings scripts/test-modeler.ts)
