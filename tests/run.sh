#!/bin/sh
# Runs every test. Add "rules" to run only the quick ones: sh tests/run.sh rules
cd "$(dirname "$0")/.." || exit 1
failed=0
node --test tests/run-plan-engine.test.js || failed=1
if [ "$1" != "rules" ]; then
  python3 tests/run_plan_app.py || failed=1
  python3 tests/run_plan_use_cases.py || failed=1
  python3 tests/strength_log_app.py || failed=1
fi
[ $failed = 0 ] && echo "Everything passed." || echo "Something failed. See above."
exit $failed
