# Training plan

Builds a training plan for one goal race, from the 5K to the marathon.
Plans are saved in the browser on your device; use Backup and export in the menu to keep a copy.

## Files
- `index.html` – the app
- `manifest.webmanifest` – name, colors, and icons for installing
- `sw.js` – offline support (bump `VERSION` after you change the app)
- `icons/` – app icons

## Changing the training rules
The first script in `index.html` holds the rules and has no page code in it.
- `CLS` – plan length, taper, longest run, and typical easy run for each goal distance
- `TAPER_LONG` and `TAPER_VOL` – how far runs drop in the last weeks
- `capLong` – how fast the long run may grow
- `SPREAD` – how weekday easy time is split into longer and shorter runs
- `SPEED` – the speed workouts
- `LAYOUTS` – the suggested weeks

## Install on your phone
1. Open https://richardbasile.github.io/training-plan/ in Chrome.
2. Menu (⋮) → Install app.
