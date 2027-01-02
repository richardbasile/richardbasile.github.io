# Tests

Checks for [Run Plan](../run-plan/) and the [Strength Log](../strength-log/). Run them before you push a change to either app.

```
sh tests/run.sh          # everything, about three minutes
sh tests/run.sh rules    # only Run Plan's training rules, a few seconds
```

## What you need
- Node 20 or newer. The rules tests use nothing else.
- Python 3 with Playwright, for the browser tests: `pip install playwright`
- Google Chrome. If it isn't installed, run `playwright install chromium`, or set `CHROME_PATH` to another Chrome.

## What's here
| File | What it checks |
|---|---|
| `run-plan-engine.test.js` | The training rules: the 12-week program matches its web page, long runs grow safely and stop at their caps, finished weeks never change, a plan in miles is the same training as one in minutes, longer races get base weeks first, and the 50K's tired-legs runs land on the right days |
| `run-plan-compare.js` | Not a pass or fail. It shows which plans a rule change alters, compared with an earlier commit |
| `run_plan_app.py` | Run Plan's screens: setup, races, goals, miles, the base a longer race needs, run/walk, the 50K, weekly layout, notes, backups, calendar, the old address, updates, and the check of saved races after one |
| `run_plan_use_cases.py` | Made-up runners who use Run Plan from setup to race day, such as a beginner without a race, a runner who gets the flu, and one who never logs. A line marked `KNOWN` is a problem that isn't fixed yet. It doesn't fail the test. When it's fixed, the line says so, and `known` changes to `s.check` |
| `strength_log_app.py` | The Strength Log's screens: logging, adding an exercise during a workout, left and right, links from Run Plan, custom programs, notes, history, backups, and offline use |
| `engine.js`, `browser.py` | Shared code |

## Changing a training rule
1. Make the change in `run-plan/index.html`.
2. Run `node tests/run-plan-compare.js`. It builds 1,500 random plans with the old and new rules, and shows how many changed and a few examples. Only the plans you meant to change should.
3. Run `sh tests/run.sh`.
4. Update How plans are built in `run-plan/README.md`, and the guide in the app. Tests check the main numbers in both, but not the explanations, so read them too.
5. If the change is a decision, add it to that app's `DECISIONS.md`.

## Good to know
- The browser tests use a temporary copy of the site, so they can't change your files.
- Random plans use fixed seeds, so a failure repeats.
- After a rebuild, some later weeks can differ by 5 minutes because saved numbers are rounded. That's expected. Finished weeks have to stay exactly the same.
- These tests can't check a real phone. Look at changes to installing, updating, or offline use on one.
