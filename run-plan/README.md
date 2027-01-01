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

On an iPhone, the installed app starts empty, even if you already started in Safari. Export a backup in Safari first, then import it in the app. These steps are also in the app: open the menu and tap **Install this app**.

## How it updates
You don't have to do anything. The version number is at the bottom of the menu.

- **When you open it,** the app loads the newest version from the website. If the site doesn't answer within 3 seconds, or you're offline, it opens the copy saved on your device.
- **While it's open,** it checks for a new version when you come back to it or get your connection back, at most once an hour.
- **When there's a new version,** it reloads by itself if nothing would be lost. If you're setting up a plan or making a change, it shows an **Update** button instead.
- **An update can change upcoming weeks** when the training rules change. For the base before a longer race, or a higher limit on the longest run, it asks first: a card on This week compares the plan with a rebuilt one, side by side, and you can keep the plan you have. The card also covers new warnings, and a longest run that changes by 10 minutes or more.
- **Your plan stays on your device.** Updates don't change where it's saved.

## How it works
The app has its own guide: open the menu and tap **User guide**. It's in `<template id="guide">` in `index.html`, so update it when the app changes.

### Setting up a plan
1. **My races:** add every race you're running and give each one a priority.
   - **A** is a goal race. The plan builds to it. You can have two if there's enough time between them.
   - **B** is a training race. The plan builds up enough to finish it comfortably, with a short taper and recovery.
   - **C** is a fun race. It counts toward your long run, and the plan doesn't build up to it.
   - **No race yet?** Pick a 5K, 10K, half marathon, or marathon, and the app picks a goal day. You can move it, or swap in a real race later.
2. **Running and strength:** enter your weekly volume, long run, and easy pace, or zeros if you're starting from zero. Choose run/walk or continuous running, and your strength program and tier.
3. **Training days:** start with a suggested week of 3, 4, or 5 runs, then move anything you like. The app suggests 3 or 4, and always 4 for a 50K. Easy weeks come every fourth week, or every third for someone who needs more recovery.

### What the plan does
- **Starts beginners with the 12-week [Beginner Runner Program](https://richardbasile.github.io/beginner-runner-program).** That applies when you start from zero for a 5K, 10K, 10-mile, half marathon, or marathon, and have enough time. It uses three running days, and you can add a fourth after it. If the race is later, the plan builds from there.
- **Asks for a base before a longer race.** If you're training for a half marathon, marathon, or 50K and don't run enough yet, the plan starts with weeks that build your base. If there isn't time for that, it says so.
- **Builds from what you do now.** Runs get longer a little at a time, with easier weeks along the way, a taper before goal races, and recovery after them.
- **Prepares you for a first 50K** with a marathon-style plan, a long run of up to 22 miles or 4 hours, and easy runs on tired legs the day after the long run.
- **Writes runs in minutes.** For a half marathon, marathon, or 50K, you can pick whole miles instead. It's the same training either way. Miles come from your easy pace, and run/walk days and speed workouts stay in minutes.
- **Adds speed work** once the base weeks are done, if you run at least four days a week. Long plans add a light one every other week before that, once you're ready.
- **Gives every race its own plan,** with a goal, effort, walk breaks if you need them, and fueling.
- **Warns you** about things like races too close together or not enough time to build.

### While you train
- **Log your runs, and the plan adapts to you.** If missed or shortened runs add up, the app offers a plan that starts from what you've been running. Logging is optional. Without it, the app assumes you're following the plan. One tap checks off a run as planned. If you ran more or less, tap the time and enter your minutes, or miles if the run is in miles. Race plans use what you logged. Check-offs also help the app decide when to suggest adding or dropping a running day.
- **Add a note** to today's run or race, or to a past one, even if you skipped it. Notes never change the plan.
- **Repeat a week** if it was rough, or switch a cross-training day to an easy run.
- **Change anything later.** Finished weeks stay as they were, and the plan rebuilds from the current week.
- **Plan a fourth running day** ahead of time. The app asks if you're ready when that week comes. If its week stops being a good one, such as after an update, the app moves it to the closest week that works and says so.

### With the Strength Log
If you say you use the Strength Log, each strength day in the current week links to that workout and passes along the week's instructions, such as half the sets. An installed iPhone app keeps its data apart from the browser, so there you open the Strength Log yourself.

### Your data
Everything is saved in the browser on your device. There's no account, and what you enter isn't sent anywhere. **Export and backup** in the menu saves a backup file, a calendar file, or a PDF. The PDF has the whole plan, with the 12-week program's walks before and after each run, and every race plan. It's laid out for landscape, so choose Landscape in the print screen. Export a backup now and then, and use it to move to a new phone.

The plan is general guidance, not medical advice.

## How plans are built
These are the rules the app follows, in the order it uses them. The reasons, and ideas that were turned down, are in [DECISIONS.md](DECISIONS.md). They're general coaching rules of thumb for the average runner, not medical advice or a replacement for a coach.

### 1. Work back from the goal race
The race date sets the end of the plan, and everything is counted back from it. A plan can have these parts, in this order:

| Part | What it's for |
|---|---|
| 12-week program | Gets someone from zero to running without a break |
| Building your base | Gets a runner to the base a longer race needs |
| Base | Longer easy runs, with no weekly speed work |
| Build | Keeps growing, and adds weekly speed work |
| Taper | Less running, so the runner is rested on race day |
| Recovery | Easy weeks after the race |

| Goal race | Weeks to aim for | Weeks with speed work, at most | Taper, with race week | Recovery weeks | Running days wanted |
|---|---|---|---|---|---|
| 5K | 8 | 5 | 1 | 1 | 3 |
| 10K | 10 | 6 | 1 | 1 | 3 |
| 10-mile | 16 | 7 | 2 | 2 | 3 |
| Half marathon | 14 | 8 | 2 | 2 | 3 |
| Marathon | 20 | 10 | 3 | 4 | 4 |
| 50K | 24 | 10 | 3 | 4 | 4 |

- A 10-mile plan aims for 12 weeks if the long run is already an hour. It has no base to meet first, so other runners need the longer one.
- A half marathon at a pace slower than 12:00 a mile aims for 18 weeks, and a marathon at about 14:00 or slower aims for 22, because the longest run takes longer to reach.
- The build is never more than about two-thirds of the weeks before the taper.
- A race on a Monday, Tuesday, or Wednesday gets one more week of taper.

### 2. Check the base
Both the time and the miles have to be there before the plan for a longer race starts.

| Goal race | Each week | Long run | Fewest weeks after that |
|---|---|---|---|
| Half marathon | 2 h and 10 miles | 1 h and 4 miles | 12 |
| Marathon | 3 h and 15 miles | 1 h 30 min and 6 miles | 16 |
| 50K | 4 h and 20 miles | 1 h 45 min and 8 miles | 18 |

- A half marathon at a pace slower than 12:00 a mile needs at least 15 weeks after the base, because its longest run is longer.
- **Enough time:** the plan starts with weeks that build the base.
- **Not enough time:** the app won't build the plan, and gives the earliest week that could work.
- **From zero:** the plan starts with the 12-week program, for a runner on three days a week with enough time: 12 weeks for a 5K or 10K, 14 for 10 miles, 24 for a half (more at a pace slower than 12:00), and longer for a marathon. Otherwise, every run starts at 20 minutes. A fourth day can start in the first easy week after the program, with at least 8 weeks to go, counting that week and race week. It never starts the week before a B race.
- **Two goal races:** the second one is checked too, from where training picks up after recovery from the first.
- Races are checked when they're added. After an update, races already in a plan are checked too, but the runner decides whether to rebuild the plan.

### 3. Set the longest run

| Goal race | Longest run |
|---|---|
| 5K | 1 h 15 min, or 45 min after the 12-week program |
| 10K | 1 h 30 min |
| 10-mile | 1 h 45 min |
| Half marathon | 2 h, or up to 2 h 30 min to reach 10 miles |
| Marathon | 20 miles or 3 h 30 min, whichever comes first, or up to 4 h to reach 16 miles |
| 50K | 22 miles or 4 h, whichever comes first |

- The longest run is in the last week before the taper.
- A runner whose long run is already longer keeps some of that, up to a quarter more than the limit and never more than 4 hours. A 50K keeps its limit.
- The weekly total aims for the longest run plus a typical easy run on each other running day: 40 min for a 5K, 45 for a 10K, 50 for 10 miles or a half, and 60 for a marathon or 50K.
- **The long run is about half of the week at most.** When it would be more, the other runs get longer, up to an average of 75 min. It can be a little more for a few weeks while they catch up. Past 55%, the app says so and suggests another running day.

### 4. Grow a little at a time
- **Week 1 is close to what the runner does now.** It's less when three runs can't hold it all, because easy runs aren't longer than the long run. The app says so.
- **The long run** grows by 5 minutes at most until it reaches 1 h 30 min. After that, it's 10 minutes or 10%, whichever is more. It's also checked against the longest run scheduled in the last 30 days, so a race or an easy week can't lead to a big jump. Runs that were missed or cut short are handled in rule 9. The 12-week program is the one exception. It keeps its own steps, which match the web page.
- **The weekly total** aims to grow by 10% or 15 minutes at most, whichever is more. Some weeks grow faster: when the plan began below what the runner does now, and in the 50K's tired-legs weeks.
- With time to spare, growth is spread out evenly instead of going as fast as it can.
- **Every fourth week is an easy one,** or every third if the runner picks that, for an older runner or anyone who needs more recovery. The long run drops to about 70% and the week to about 75%. There's no speed work.
  - **There are never more than three weeks in a row without one,** or two if the runner picked every third (three at the start of a plan). Race weeks count toward that. The 12-week program doesn't.
  - They're planned back from the taper, with an extra one where the weeks don't divide evenly.
  - One goes before a B race under 10 miles, not on it, because the race takes the long run's place. It also moves off a C race of 5 miles or more when there's room.
- **When a marathon's longest run is over 3 hours,** the week before it is an easy week. A 50K has its own easy weeks near the race.

### 5. Fill in the week
- **Easy runs** are 20 to 90 minutes. They're shorter next to the long run, on strength days, and after speed work. They can be 15 minutes in race week, or when the runner's weekly time is spread thin.
- **Speed work** is once a week in the build, for a runner on four or more days who picked a speed day, runs without walk breaks, and averages at least 25 minutes on weekdays.
  - The kind depends on the race: short, hard repeats for a 5K, a mix of comfortably hard and hard for a 10K, comfortably hard for a 10-mile or half, and comfortably hard and marathon effort for a marathon or 50K.
  - Hard workouts with 1 or 2 min repeats can be run on flat ground or up a gentle hill, at the same time and effort. The runner chooses on the day, and the plan stays the same.
  - Workouts move up one step at a time, with at least 10 easy minutes before and after.
  - It waits four weeks after a runner goes from three days to four.
  - Long plans add a light one every other week during the base, after 12 weeks of running without walk breaks and four weeks at four days.
- **Strides** go on one easy run a week from week 3, once weekday runs have no walk breaks.
- **Run/walk:** someone who already runs with walk breaks keeps the same interval through race day, unless they choose to build to continuous.
  - The times on screen, including the week's total and the long run, add up the whole intervals. That can be a minute or two off the planned minutes, which the training rules still use.
  - Only the 12-week program has walks before and after a run.
  - Building moves up one step each week that isn't easy, from 30 seconds of running to 40 minutes, and then the walk breaks end. Long runs stay one step behind.
- **Cross-training** is about as long as that week's average weekday run, from 15 to 60 minutes.
- **Strength** is half the sets in an easy week. The heavy program changes to one maintenance lift a week for up to the last six weeks before the taper, and stops the week of the race.

### 6. Taper, race, and recover
- **Taper:** compared with the last full week, the first taper week is about two-thirds to three-quarters as much running. A marathon's or 50K's second one is about half to 60%. Race week is about 20–35%, not counting the race. The day before the race is rest. A speed workout is 60 min at most in the first taper week, and 50 in the second.
- **Recovery:** the first run back is at least 2 days after a 5K or 10K, 3 days after 10 miles or a half, and more than a week after a marathon or 50K. Runs are short and easy.
- **Training starts again** at about 75% of where it was, or 65% after a marathon or 50K.

### 7. Fit in the other races
- **B races:** the long run reaches 70% of the race time first. A B race of 10 miles or more gets a lighter week before it and 5–7 easy days after. From 5 to 10 miles, it's three lighter days.
- **C races** take the place of a long run within two days, or of that day's run.
- **A second goal race** needs time for recovery from the first, plus at least 3 weeks for a 5K, 4 for a 10K, 5 for 10 miles, 6 for a half, 8 for a marathon, or 12 for a 50K. A half or longer also needs its base (rule 2), and more weeks if that has to be built.
- **Walk breaks on race day** are planned when the longest run of the last six weeks is under 70% of the race time at easy pace. If logged runs came up short in the last 30 days, only those 30 days count. The shorter it is, the more often the breaks come. An hour of running is enough for a 10K at any pace. Everyone walks some of a 50K.
- **Race plans use what was logged** once three runs are checked off. From the first check-off on, a run that isn't checked off counts as missed. Runs still to come count as planned. Someone who doesn't log gets a race plan based on the schedule.
- **50K:** easy runs on tired legs go the day after the long run, about nine, seven, and four weeks before the race.

### 8. Write it in minutes or miles
- Every plan is built in minutes. Miles are worked out at the end from the runner's easy pace, so the training is the same.
- Miles are only for a half marathon or longer. Long runs round down and grow one mile at a time, so a few plans peak a mile or more short. Easy runs round to the nearest mile, and make up the difference.

### 9. Adjust when runs are missed or cut short
This only applies to a runner who logs: at least three runs checked off. From the first check-off on, a run that isn't checked off counts as missed. The app offers a change and shows both plans side by side. The runner decides.

**It offers to adjust the plan when either is true:**
- **Less than 80% of the planned time** was run over the last three weeks.
- **The next long run is more than 20% longer** than the longest run in the last three weeks, and that run was shorter than planned.

**The adjusted plan starts from what was run:**
- **The long run** is one normal step (rule 4) past the longest run in the last three weeks. It's never longer than the plan already had.
- **The weekly total** is the average of the last three weeks, not counting easy weeks or weeks without a run.
- **After time off,** both start from part of the last full week: about 75% after two weeks without a run, 60% after three, and 50% after four. After five weeks or more, the app asks the runner to update their current running instead.
- From there it builds by the same rules as any plan. If there isn't time to reach the usual longest run, the app says so, and the race plan may add walk breaks.

**In the 12-week program,** the weeks are fixed, so the app suggests repeating instead:
- It asks when two or more of last week's runs were missed or cut to less than 80%. The program picks up at the first week that was missed.
- After two weeks without a run, it goes back to the last week that was finished, and one week further for each week after that. After five weeks, it asks the runner to update their current running.
- Without a race, the goal day moves back by the same number of weeks.

**After three weeks without a check-off, it asks:** "Have you been away?"
- **If they've been away,** it offers the plan above. In a taper there's no time to rebuild, so it says not to catch up, and the race plan counts those runs as missed.
- **If they've been running without logging,** those runs count as planned, and the app stops asking until they've logged three more.

**It stays out of the way:**
- Missed minutes are never added to later runs, and running more than planned doesn't speed up the plan.
- If the runner keeps the plan, it doesn't ask again for three weeks, or one week in the program. If there still isn't a run after another week, it asks sooner.
- It doesn't ask over a small change: the next four weeks have to drop by at least 5%, or their long runs by 10 min.
- A week without a run is time off, so it doesn't lead to a suggestion to run fewer days.
- It doesn't ask during recovery or the three weeks after an adjustment. In a taper, it only asks about three weeks or more without a run.
- A run cut to less than 80% doesn't count as finished when the app decides whether to suggest adding or dropping a running day.

### What the app refuses, and what it warns about
- **It won't build** a longer race without time for a base, a 50K from zero, a marathon from zero without a race date, a goal race longer than a 50K, more than two goal races, two goal races too close together, or two races on one day.
- **It warns about** a short plan, too few running days, races close together, a B race that's a marathon or longer, and a race that will take much longer than the longest run. The runner decides.

## For developers
There's no build step. The app is one HTML file.

- `index.html` – the app
- `sw.js` – offline support
- `manifest.webmanifest` – name, colors, and icons for installing
- `icons/` – app icons

### Before you change anything
- **[DECISIONS.md](DECISIONS.md)** has what was decided and why, including ideas that were turned down.
- **[How plans are built](#how-plans-are-built)** has the rules. If you change one, change it there and in the app's guide too.
- **[Tests](../tests/)** check both apps. Run `sh tests/run.sh` before you push.

### Releasing a version
Pushing to `master` publishes the site through GitHub Pages. For every change to the app, raise the number in both places so they match:
- `VERSION` in `sw.js`
- `Version` at the bottom of the menu in `index.html`

An open app compares its version with the one online. If the numbers aren't raised, open apps won't know there's an update.

### Shared code
`Update` (automatic updates) and `Install` (install help) in `index.html` are the same in both apps, so change them in both.

### Checking saved plans after an update
`checkUp` runs once for each version, when This week opens. `findings` builds the plan again with the current rules and compares the training. It lists what would change, such as base weeks or a longer longest run, along with goal races too close together, and the usual warnings. Only things the runner hasn't seen show up. `rv` in the saved plan keeps track of that. If you add or change a rule that can affect a saved race, and the plan doesn't already warn about it, add it to `findings`.

### The old name
This app was called Training Plan, at `/training-plan/`, through version 49. That folder now sends people here. On a phone with the old app installed, it explains how to switch and can export a backup. Its `Version` number tells open copies of the old app to reload, so leave it at 50 or higher. Saved plans, calendar event IDs, and backups from the old app still work, so keep `trainplan.v1`, the `-training-plan@` IDs, and the `training-plan` check in the import.

### Saved plan
The plan is in `trainplan.v1` in the browser's storage. Two copies of the app can be open, so `pull` takes in the other copy's changes. A plan that can't be read is set aside in `trainplan.v1.bad`.
Notes are in `notes`, by date and kind of run, with the same keys as `done`. If a rebuild takes that run off the day, the note still shows there.

### Where the training rules are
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
- `FIFTH` – how long a marathon has to take at easy pace, in minutes, before Training days suggests a fifth running day
- `startDays` – the running days suggested during setup
- `HELPS` – the distance, in miles, from which a planned fourth running day is recommended; `goodWeeks` finds the weeks it can start
- `TAPER_LONG` and `TAPER_VOL` – how far runs drop in the last weeks
- `MIN_EASY` – shortest easy run outside race week, in minutes
- `capLong` – how fast the long run may grow
- `inMiles` – writes the miles on a finished plan when the runner picks miles (`by` in the settings). `m` on a run is always the planned minutes. `dm` is the miles to show, and `dt` is how long they take. `MILES` is the distance a goal race has to be longer than, and `SPARE` is how much a long run can round up, in miles
- `LADDER` – the run/walk steps for someone building to continuous. Saved plans store a step by its number, and one past the end means continuous. If you add or remove steps, move saved plans along in `clean` (see `rs`)
- `SHARE` – how midweek time is split when there is a speed day (speed 25, easy 15, flexible day 10)
- `xtFor` – cross-training minutes, set from that week’s running (15–60 min)
- `SPREAD` – how weekday easy time is split when there is no speed day
- `SPEED` – the speed workouts, easiest first. A runner moves up one step at a time from the last one they were given
- `LIGHT` – light speed work during a long base: when it can start, how often it comes, and how far it stays from races
- `BEHIND` – when to offer a plan built from what the runner logged (rule 9). `behind` checks for it and builds the plan. `adv.noBack` is the day it can ask again, and `adv.ran` is the day the runner said they'd been running without logging
- `FULL` – how much of a run has to be done for it to count as finished
- `HALF`, `MID`, and `OVER` – the most of the week the long run should be, how long the other runs can get to make room, and when to warn
- `CUT` – how often an easy week comes. `cut` in the settings is 3 for a runner who picked every third week
- `TAPER_SPEED` – the longest speed workout in each taper week
- `LAYOUTS` – the suggested weeks
