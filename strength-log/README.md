# Strength log

Workout tracker for Strength for Runners (three bodyweight tiers and three heavy tiers).
Workouts are saved in the browser on your phone; use Export on the home screen to back them up.

## Files
- `index.html` – the app
- `manifest.webmanifest` – name, colors, and icons for installing
- `sw.js` – offline support (after you change the app, raise the number in `VERSION` here and in `Version` at the bottom of the menu in `index.html`, so they match). The app compares that number with the one online to update itself (`Update` in `index.html`, the same in both apps)
- `icons/` – app icons

## Saved workouts
Workouts are in `strlog.sessions` in the browser's storage. Two copies of the app can be open, so `mergeLocal` takes in the other copy's changes before each save. Anything that can't be read is set aside in `strlog.sessions.bad`, and Backup offers to save or delete it.
Settings are in `strlog.prefs`. `on` holds which programs show on the Workouts screen. Backups include the settings, and they're only imported when there are no workouts yet.
A workout left open from an earlier day closes after `IDLE` (3 hours) without a change.

## Links from the training plan
`#do=<workout>.<instructions>` opens a workout, such as `#do=hv-p2-1.half`. Workout keys are in `W` in `index.html`.
Instructions are `back`, `half`, `taper`, `vol`, `nojump`, and `onejump`, joined with a dash. The training plan writes these in `logDo`.
After `AWAY` days (21) without lifting, the app uses `back` by itself: 2 sets at about 70% of your last weights.

## Install on your phone
Steps for iPhone and Android are at https://richardbasile.github.io/install-apps, and in the app menu under Install this app.
The install code (`Install` in `index.html`) is the same in both apps, so change it in both.
