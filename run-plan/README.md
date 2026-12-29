# Run Plan

A web app that builds a week-by-week running plan for one or two goal races, from the 5K to the 50K. It schedules your runs, strength work, core, and cross-training around the days you have.

**Open it:** https://richardbasile.github.io/run-plan/

It goes with the [Strength Log](../strength-log/), which is optional.

## Install it
It's free, needs no account, and isn't in the App Store or Google Play. You add it to your phone from the web page.

**iPhone or iPad:** install it before you start using it. Safari can erase what you save if you don't come back for about a week, but the installed app keeps it.
1. Open [the app](https://richardbasile.github.io/run-plan/) in Safari.
2. Tap the three dots by the address bar, then **Share**. If you don't see the dots, tap the Share button, a square with an arrow pointing up.
3. Scroll down and tap **Add to Home Screen**.
4. Leave **Open as Web App** on if you see it, then tap **Add**.
5. Open the app from its new icon, not from Safari.

**Android:** open [the app](https://richardbasile.github.io/run-plan/) in Chrome and tap **Install** if you see it. If not, tap the three dots at the top right, then **Add to Home screen** or **Install app**.

**Computer:** use it in any current browser. Nothing to install.

On an iPhone, the installed app starts empty, even if you already started in Safari. Export a backup in Safari first, then import it in the app. More help is at [Install the Apps](https://richardbasile.github.io/install-apps).

## How it updates
You don't have to do anything. The version number is at the bottom of the menu.

- **When you open it,** the app loads the newest version from the website. If the site doesn't answer within 3 seconds, or you're offline, it opens the copy saved on your device.
- **While it's open,** it checks for a new version when you come back to it or get your connection back, at most once an hour.
- **When there's a new version,** it reloads by itself if nothing would be lost. If you're setting up a plan or making a change, it shows an **Update** button instead.
- **Your plan stays on your device.** Updates don't change where it's saved.

## How it works
The app has its own guide: open the menu and tap **User guide**. It's in `<template id="guide">` in `index.html`, so update it when the app changes.

### Setting up a plan
1. **Races:** add every race you're running and give each one a priority.
   - **A** is a goal race. The plan builds to it. You can have two if there's enough time between them.
   - **B** is a training race. The plan builds up enough to finish it comfortably, with a short taper and recovery.
   - **C** is a fun race. It counts toward your long run, and the plan doesn't build up to it.
   - **No race yet?** Pick a 5K, 10K, half marathon, or marathon, and the app picks a goal day. You can move it, or swap in a real race later.
2. **Current running:** enter your weekly volume, long run, and easy pace, or zeros if you're starting from zero. Choose run/walk or continuous running, and your strength program and tier.
3. **Weekly layout:** start with a suggested week of 3, 4, or 5 runs, then move anything you like. The app suggests 3 or 4, and always 4 for a 50K.

### What the plan does
- **Starts beginners with the 12-week [Beginner Runner Program](https://richardbasile.github.io/beginner-runner-program).** That applies when you start from zero for a 5K, 10K, or half marathon, run three days a week, and have enough time. If the race is later, the plan builds from there.
- **Asks for a base before a longer race.** If you're training for a half marathon, marathon, or 50K and don't run enough yet, the plan starts with weeks that build your base. If there isn't time for that, it says so.
- **Builds from what you do now.** Runs get longer a little at a time, with easier weeks along the way, a taper before goal races, and recovery after them.
- **Prepares you for a first 50K** with a marathon-style plan, a long run of up to 22 miles or 4 hours, and easy runs on tired legs the day after the long run.
- **Writes runs in minutes.** For a half marathon, marathon, or 50K, you can pick whole miles instead. It's the same training either way. Miles come from your easy pace, and run/walk days and speed workouts stay in minutes.
- **Adds speed work** once the base weeks are done, if you run at least four days a week. Long plans add a light one every other week before that, once you're ready.
- **Gives every race its own plan,** with a goal, effort, walk breaks if you need them, and fueling.
- **Warns you** about things like races too close together or not enough time to build.

### While you train
- **Check off** runs and workouts as you do them. Check-offs help the app decide when to suggest adding or dropping a running day.
- **Repeat a week** if it was rough, or switch a cross-training day to an easy run.
- **Change anything later.** Finished weeks stay as they were, and the plan rebuilds from the current week.
- **Plan a fourth running day** ahead of time. The app asks if you're ready when that week comes.

### With the Strength Log
If you say you use the Strength Log, each strength day in the current week links to that workout and passes along the week's instructions, such as half the sets. An installed iPhone app keeps its data apart from the browser, so there you open the Strength Log yourself.

### Your data
Everything is saved in the browser on your device. There's no account, and what you enter isn't sent anywhere. **Backup and export** in the menu saves a backup file, a calendar file, or a PDF. Export a backup now and then, and use it to move to a new phone.

The plan is general guidance, not medical advice.

## For developers
There's no build step. The app is one HTML file.

- `index.html` – the app
- `sw.js` – offline support
- `manifest.webmanifest` – name, colors, and icons for installing
- `icons/` – app icons

### Before you change anything
- **[DECISIONS.md](DECISIONS.md)** has what was decided and why, including ideas that were turned down.
- **[Tests](../tests/)** check both apps. Run `sh tests/run.sh` before you push.

### Releasing a version
Pushing to `master` publishes the site through GitHub Pages. For every change to the app, raise the number in both places so they match:
- `VERSION` in `sw.js`
- `Version` at the bottom of the menu in `index.html`

An open app compares its version with the one online. If the numbers aren't raised, open apps won't know there's an update.

### Shared code
`Update` (automatic updates) and `Install` (install help) in `index.html` are the same in both apps, so change them in both.

### The old name
This app was called Training Plan, at `/training-plan/`, through version 49. That folder now sends people here. On a phone with the old app installed, it explains how to switch and can export a backup. Its `Version` number tells open copies of the old app to reload, so leave it at 50 or higher. Saved plans, calendar event IDs, and backups from the old app still work, so keep `trainplan.v1`, the `-training-plan@` IDs, and the `training-plan` check in the import.

### Saved plan
The plan is in `trainplan.v1` in the browser's storage. Two copies of the app can be open, so `pull` takes in the other copy's changes. A plan that can't be read is set aside in `trainplan.v1.bad`.

### Changing the training rules
The first script in `index.html` holds the rules and has no page code in it.
- `CLS` – plan length, taper, longest run, and typical easy run for each goal distance, plus the least weekly running to start a marathon build from, the recovery weeks after a goal race, and the weeks needed before a second one
- `FAR` – how far the long run goes for a half marathon, marathon, and 50K, which depends on easy pace. `clsFor` applies it
- `EASE` – when the week before the longest run is an easy one
- `BASE` – the running needed before a half marathon, marathon, or 50K plan, and the fewest weeks after it. `bq` on a goal race means it's checked, and those weeks have the phase `prep`
- `START` – the 12-week program, run for run. It has to match `beginner-runner-program.html`, so change both. `starter` decides when a plan uses it, and `startWeeks` builds the weeks
- `START_MAX` – the longest run when training for a 5K continues after the program
- `goalDay` – picks the day for a goal without a race (`nr` on the race). `mv` means the runner moved it
- `ULTRA` – the 50K plan: how far the long run goes, when the tired-legs runs come and how long they are, which weeks are easier, and how much longer trail miles take
- `REC_VOL` and `REC_LONG` – how much to run in the recovery weeks after each goal race
- `B_SHARE` – how much of a B race's time the long run should reach first; `LONG_B` – miles from which a B race gets a lighter week before it; `MID_B` – miles from which three lighter days follow one
- `SPACE` – how far apart B races should be from each other, from a goal race, and from C races, and how many fit before a goal race; `raceWarn` writes the warnings
- `racePlan` – walk breaks and effort for each race, from how much training comes before it
- `RESTART` – where training picks up after recovery
- `ASK` – when the app suggests one running day more or fewer; `days` in `CLS` is how many a distance needs
- `FIFTH` – how long a marathon has to take at easy pace, in minutes, before Weekly layout suggests a fifth running day
- `startDays` – the running days suggested during setup
- `HELPS` – the distance, in miles, from which a planned fourth running day is recommended; `goodWeeks` finds the weeks it can start
- `TAPER_LONG` and `TAPER_VOL` – how far runs drop in the last weeks
- `MIN_EASY` – shortest easy run outside race week, in minutes
- `capLong` – how fast the long run may grow
- `inMiles` – writes the miles on a finished plan when the runner picks miles (`by` in the settings). `m` on a run is always the planned minutes. `dm` is the miles to show, and `dt` is how long they take. `MILES` is the distance a goal race has to be longer than, and `SPARE` is how much a long run can round up, in miles
- `LADDER` – the run/walk steps; long runs stay one step behind the weekday runs
- `SHARE` – how midweek time is split when there is a speed day (speed 25, easy 15, flexible day 10)
- `xtFor` – cross-training minutes, set from that week’s running (15–60 min)
- `SPREAD` – how weekday easy time is split when there is no speed day
- `SPEED` – the speed workouts, easiest first. A runner moves up one step at a time from the last one they were given
- `LIGHT` – light speed work during a long base: when it can start, how often it comes, and how far it stays from races
- `LAYOUTS` – the suggested weeks
