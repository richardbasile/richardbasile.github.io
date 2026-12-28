# Strength log

Workout tracker for Strength for Runners (three bodyweight tiers and three heavy tiers).
Workouts are saved in the browser on your phone; use Export on the home screen to back them up.

## Files
- `index.html` – the app
- `manifest.webmanifest` – name, colors, and icons for installing
- `sw.js` – offline support (after you change the app, raise the number in `VERSION` here and in `Version` at the bottom of the menu in `index.html`, so they match). The app compares that number with the one online to update itself (`Update` in `index.html`, the same in both apps)
- `exercises.json` – the exercises people can pick from when they build a workout. The app loads it only then. Each has an `id` that never changes, a name `n`, muscle group `g`, equipment `e`, range `r`, unit `u`, weight `w` (n none, w weights, b barbell, o optional), `s` for per side, `L` for lifts that go up in bigger steps, and `h`, how to do it
- `icons/` – app icons

## Saved workouts
Workouts are in `strlog.sessions` in the browser's storage. Two copies of the app can be open, so `mergeLocal` takes in the other copy's changes before each save. Anything that can't be read is set aside in `strlog.sessions.bad`, and Backup offers to save or delete it.
Settings are in `strlog.prefs`. `on` holds which programs show on the Workouts screen. Backups include the settings, and they're only imported when there are no workouts yet.
A workout left open from an earlier day closes after `IDLE` (3 hours) without a change.

## Programs people make
`strlog.my` holds them: `p` lists programs, and `w` holds the workouts that aren't as written. A program lists workouts by key, from `W` or from `my.w`. Its `base` is the program and tier it was copied from, such as `hv-p2`, or empty for a blank one. A customized workout's `from` is the workout it was copied from. A finished workout keeps its own copy of the plan (`spec`), so later changes don't affect history.
To rename an exercise, add the old name to `RENAMED`, so past workouts follow.

## Links from the training plan
The link opens the runner's own version of the workout if a program that's turned on has one (`mineFor`). That's a copy of it, or one with `use` set to it. `use` can also fit every tier, such as `hv-*-1`. If several programs fit, the one last used comes first.
`#do=<workout>.<instructions>` opens a workout, such as `#do=hv-p2-1.half`. Workout keys are in `W` in `index.html`.
Instructions are `back`, `half`, `taper`, `vol`, `nojump`, and `onejump`, joined with a dash. The training plan writes these in `logDo`.
After `AWAY` days (21) without lifting, the app uses `back` by itself: 2 sets at about 70% of your last weights.

## Install on your phone
Steps for iPhone and Android are at https://richardbasile.github.io/install-apps, and in the app menu under Install this app.
The install code (`Install` in `index.html`) is the same in both apps, so change it in both.
