# Strength Log decisions

What was decided, why, and what was turned down. Read this before changing the programs or how logging works. The [README](README.md) covers how the app works and how its data is stored.

These are general coaching choices, not medical advice.

## How to work on it
- Explain a change to the programs and get a yes before building it. Small wording fixes can go straight in.
- The programs are on three pages, so change them together: [bodyweight](../bodyweight-strength-for-runners.html), [heavy](../heavy-strength-for-runners.html), and this app. Run Plan names the same workouts.
- Test, raise the version number in both places, and push to a branch. Merge to `master` only after Richard says so, because that publishes it.
- Never lose a workout. Old workouts, backups, and links have to keep working after a change.

## The programs
- **Both programs have Tiers 1–3.** Heavy used to say "Phase." Names always start with the program, such as "Heavy Tier 2," because the two sets of tiers aren't the same.
- **Heavy is two lifts a week,** squat and row, then hinge and bench. In race season, one maintenance lift takes their place.
- **Each heavy tier has its own maintenance lift,** at the same weights with two sets. It covers everything once a week, because switching between Lift 1 and Lift 2 would leave two weeks between squats. Bench and row are separate exercises, and there are no calf raises in it.
- **Bodyweight push-ups are on Day A and Day B, not in Core.** Heavy Core has none either, since the lifts already include bench and shoulder presses. The days also have lateral lunges and a wall sit. Turned down: extra hamstring work.
- **Bird dogs in Core keep the knees down in every tier.** Turned down: the knee hover, which is too tiring right before a run. It's still in the exercise list.
- **Core and runner essentials can go before or after an easy run.** The round is short and the run is easy, so either order works, and the runner picks the one they'll finish. That includes the hops, which are short and low. They get a few easy calf raises first if there hasn't been a run, and nothing else in Core or essentials needs a warm-up. They stay two workouts, because race week and the first recovery week drop essentials and keep Core. Core is light and has no impact, while essentials work the calves and inner thighs harder. Core is there to keep moving, not for fitness, so it's fine to skip it those weeks.
- **Rest in Heavy Tier 3 is 2–3 minutes on the main lifts and 1–2 on the rest.** That was chosen over cutting exercises, to stay within 45–50 minutes.
- **A suitcase carry is an option wherever there's a farmer's carry.**
- **After three weeks off, start lighter:** 2 sets at about 70% for Heavy, or one round for Bodyweight.

## Logging
- **An exercise done one side at a time gets L and R boxes by itself.** Turned down: a "Log each side" button. For someone's own exercise, they say whether it's one side at a time.
- **The weaker side is the one that counts** for progress and the next target.
- **A lighter week doesn't lower the next one.** After half the sets, the next normal workout goes back to the full number.
- **Finishing with sets typed but not checked asks what to do,** so nothing is dropped or counted by mistake.
- **An exercise can be added during a workout, for today or every time.** The app asks each time, because both are common. The workout in progress keeps its place and its sets either way, and Remove only takes the exercise out of today's.
- **Adding one every time never changes a program as written.** It goes in the runner's own copy, and the app makes one if there isn't any. It says so before it does. Their copy becomes the program on screen, so next time they start the version with the new exercise.
- **Notes go on an exercise or on the whole workout.** The last note on an exercise shows the next time, because that's when it helps. It has a date, since it can be an old one. Add note is a plain link, not a full-width button, because it repeats under every exercise.
- **A workout with only a note is kept,** such as “skipped, sore shoulder.” It doesn't count as a workout, so it can't hide three weeks off.
- **Reps go up before weight.** The app suggests more weight only once every set reaches the top of its range. On a small dumbbell lift, 5 lb can be a 50% jump.

## Programs people make
- **Three ways to start:** use a program as written, copy a tier and change it, or start blank. A copy brings every workout, and any of them can stay as written, such as changing Lift 1 and Lift 2 but keeping Core and runner essentials.
- **A copy keeps its tier in its name and in its data,** so Run Plan's links open the right version. A workout built from scratch can be set to stand in for one.
- **The exercise list is a file on the site,** loaded only when someone builds a workout, so the app stays small. Exercise ids never change. New ones get a coaching review first. No pictures or videos.
- **One exercise, one name.** It's "Full side plank with leg raise" everywhere. An old name goes in `RENAMED`, so past workouts follow.

## Menu, programs, and history
- **The menu has two groups, Train and App.** Programs has its own page. It used to be in Settings, where people wouldn't look for customizing one or building their own. Settings is only the bar weight and units.
- **The Programs page chooses which programs show.** At least one stays on.
- **History shows everything by date,** including programs that are turned off.
- **The log works without Run Plan,** and the other way around.

## The app
- **Workouts stay on the device.** There's no account and nothing is sent anywhere, so backups matter.
- **Two copies can be open at once,** such as a tab and the installed app, and neither overwrites the other.
- **It updates itself,** but never in the middle of a workout without asking.
