# Strength Log

A web app for logging strength workouts, made for runners. It comes with two programs, Heavy and Bodyweight, each with three tiers. You can use them as written, customize a copy, or build your own.

**Open it:** https://richardbasile.github.io/strength-log/

It works by itself or with [Run Plan](../run-plan/).

## Install it
It's free, needs no account, and isn't in the App Store or Google Play. You add it to your phone from the web page.

**iPhone or iPad:** install it before you start using it. Safari can erase what you save if you don't come back for about a week, but the installed app keeps it.
1. Open [the app](https://richardbasile.github.io/strength-log/) in Safari.
2. Tap the three dots by the address bar, then **Share**. If you don't see the dots, tap the Share button, a square with an arrow pointing up.
3. Scroll down and tap **Add to Home Screen**.
4. Leave **Open as Web App** on if you see it, then tap **Add**.
5. Open the app from its new icon, not from Safari.

**Android:** open [the app](https://richardbasile.github.io/strength-log/) in Chrome and tap **Install** if you see it. If not, tap the three dots at the top right, then **Add to Home screen** or **Install app**.

**Computer:** use it in any current browser. Nothing to install.

On an iPhone, the installed app starts empty, even if you already started in Safari. Export a backup in Safari first, then import it in the app. These steps are also in the app: open the menu and tap **Install this app**.

## How it updates
You don't have to do anything. The version number is at the bottom of the menu.

- **When you open it,** the app loads the newest version from the website. If the site doesn't answer within 3 seconds, or you're offline, it opens the copy saved on your device.
- **While it's open,** it checks for a new version when you come back to it or get your connection back, at most once an hour.
- **When there's a new version,** it reloads by itself if nothing would be lost. If you're in the middle of a workout or adding your own exercise, it shows an **Update** button instead.
- **Your workouts, programs, and settings stay on your device.** Updates don't change where they're saved.

## How it works
The app has its own guide: open the menu and tap **User guide**. It's in `<template id="guide">` in `index.html`, so update it when the app changes.

### Logging a workout
1. Pick a program, a tier, and a workout.
2. Enter your working weight. The app fills in last time's weight and works out warm-up sets, with plates per side for a barbell.
3. Check off each set as you do it. That starts the rest timer.
4. Tap **Finish**. If you typed reps but didn't check off a set, the app asks whether to count it.

Exercises done one side at a time have separate boxes for left and right. The app goes by the weaker side for your bests and weight suggestions.

**To add an exercise partway through,** tap **+ Add exercise** below the last one. Pick from the list or add your own, then choose **Just today** or **Every time**. Every time also adds it to your own program. Heavy and Bodyweight stay as written, so the app adds it to your copy of that tier, or makes one.

**Notes** are optional. Tap **Add note** under an exercise, or **Add workout note** at the bottom. Your last note on an exercise shows above its sets the next time you do it. You can add, change, or delete notes later in History.

Tap an exercise's name for how to do it. When you reach the top of the rep range on every set, the app suggests a heavier weight next time.

### Programs
- **As written:** Heavy uses weights, from dumbbells to barbells. Bodyweight needs little equipment. Both include core and runner essentials.
- **Customized:** copy a whole tier, then change only the workouts you want.
- **Your own:** start from a blank program. Pick from 150 exercises or add your own. Turn on **One side at a time** for an exercise to log left and right.

Turn programs on or off in **Programs**, in the menu. Turning one off only hides it.

### History and progress
- **History** shows every workout by date, from every program, with a calendar to jump to a day.
- **Progress** shows charts, bests, and estimated one-rep max for each exercise.

### Lighter weeks
After three weeks or more without lifting, the app starts you lighter: 2 sets at about 70% of your previous weights for Heavy, or one round for Bodyweight.

### With Run Plan
Run Plan can link straight to a workout and pass along that week's instructions, such as half the sets. If you've made your own version of that workout, the link opens yours. For a workout you built from scratch, set **Use this for** on its edit screen.

### Your data
Everything is saved in the browser on your device. There's no account, and what you enter isn't sent anywhere. **Backup** in the menu exports your history, programs, and settings as a file. Export one now and then, and use it to move to a new phone.

The programs are general guidance, not medical advice.

## For developers
There's no build step. The app is one HTML file.

- `index.html` – the app
- `sw.js` – offline support
- `exercises.json` – the exercises people can pick from when they build a workout. The page loads it only then, and `sw.js` saves it for offline use. Each has an `id` that never changes, a name `n`, muscle group `g`, equipment `e`, range `r`, unit `u`, weight `w` (n none, w weights, b barbell, o optional), `s` for per side, `L` for lifts that go up in bigger steps, and `h`, how to do it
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

### Saved workouts
Workouts are in `strlog.sessions` in the browser's storage. Two copies of the app can be open, so `mergeLocal` takes in the other copy's changes before each save. Anything that can't be read is set aside in `strlog.sessions.bad`, and Backup offers to save or delete it.
Settings are in `strlog.prefs`. `on` holds which programs show on the Workouts screen. Backups include the settings, and they're only imported when there are no workouts yet.
When each side is logged, a set has `l` and `rt`, and `r` is the lower of the two.
An exercise added during a workout keeps its plan in `add`, on its entry in the workout's `sl`. `slotSpec` looks there first, so workouts as written need no copy of the whole plan. `kept` means it also went into the runner's program.
A note is a `note` string, on the workout or on an exercise's log, up to 500 characters. A workout with only a note is kept in History, but `finished` leaves it out, so it doesn't count as a workout done.
A workout left open from an earlier day closes after `IDLE` (3 hours) without a change.

### Programs people make
`strlog.my` holds them: `p` lists programs, and `w` holds the workouts that aren't as written. A program lists workouts by key, from `W` or from `my.w`. Its `base` is the program and tier it was copied from, such as `hv-p2`, or empty for a blank one. A customized workout's `from` is the workout it was copied from. A finished workout keeps its own copy of the plan (`spec`), so later changes don't affect history.
Adding an exercise for good during a workout goes through `keepPlan`, which picks the program: the workout's own, then the one on screen, then the one Run Plan would open, then one that's turned off, then a new copy.
To rename an exercise, add the old name to `RENAMED`, so past workouts follow.

### Links from Run Plan
The link opens the runner's own version of the workout if a program that's turned on has one (`mineFor`). That's a copy of it, or one with `use` set to it. `use` can also fit every tier, such as `hv-*-1`. If several programs fit, the one last used comes first.
`#do=<workout>.<instructions>` opens a workout, such as `#do=hv-p2-1.half`. Workout keys are in `W` in `index.html`.
Instructions are `back`, `half`, `taper`, `vol`, `nojump`, and `onejump`, joined with a dash. Run Plan writes these in `logDo`.
After `AWAY` days (21) without lifting, the app uses `back` by itself: 2 sets at about 70% of your last weights.
