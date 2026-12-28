# Training plan

Builds a training plan for one or two goal races, from the 5K to the marathon.
Plans are saved in the browser on your device; use Backup and export in the menu to keep a copy.

## Files
- `index.html` – the app
- `manifest.webmanifest` – name, colors, and icons for installing
- `sw.js` – offline support (after you change the app, raise the number in `VERSION` here and in `Version` at the bottom of the menu in `index.html`, so they match). The app compares that number with the one online to update itself (`Update` in `index.html`, the same in both apps)
- `icons/` – app icons

## Saved plan
The plan is in `trainplan.v1` in the browser's storage. Two copies of the app can be open, so `pull` takes in the other copy's changes. A plan that can't be read is set aside in `trainplan.v1.bad`.

## Changing the training rules
The first script in `index.html` holds the rules and has no page code in it.
- `CLS` – plan length, taper, longest run, and typical easy run for each goal distance, plus the least weekly running to start a marathon build from, the recovery weeks after a goal race, and the weeks needed before a second one
- `REC_VOL` and `REC_LONG` – how much to run in the recovery weeks after each goal race
- `B_SHARE` – how much of a B race's time the long run should reach first; `LONG_B` – miles from which a B race gets a lighter week before it; `MID_B` – miles from which three lighter days follow one
- `SPACE` – how far apart B races should be from each other, from a goal race, and from C races, and how many fit before a goal race; `raceWarn` writes the warnings
- `racePlan` – walk breaks and effort for each race, from how much training comes before it
- `RESTART` – where training picks up after recovery
- `ASK` – when the app suggests one running day more or fewer; `days` in `CLS` is how many a distance needs
- `HELPS` – the distance, in miles, from which a planned fourth running day is recommended; `goodWeeks` finds the weeks it can start
- `TAPER_LONG` and `TAPER_VOL` – how far runs drop in the last weeks
- `MIN_EASY` – shortest easy run outside race week, in minutes
- `capLong` – how fast the long run may grow
- `LADDER` – the run/walk steps; long runs stay one step behind the weekday runs
- `SHARE` – how midweek time is split when there is a speed day (speed 25, easy 15, flexible day 10)
- `xtFor` – cross-training minutes, set from that week’s running (15–60 min)
- `SPREAD` – how weekday easy time is split when there is no speed day
- `SPEED` – the speed workouts
- `LAYOUTS` – the suggested weeks

## Install on your phone
Steps for iPhone and Android are at https://richardbasile.github.io/install-apps, and in the app menu under Install this app.
The install code (`Install` in `index.html`) is the same in both apps, so change it in both.
