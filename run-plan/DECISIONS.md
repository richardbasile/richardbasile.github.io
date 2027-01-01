# Run Plan decisions

What was decided, why, and what was turned down. Read this before changing how plans are built. The [README](README.md) has the rules themselves, under How plans are built, and where each one lives in the code.

These are general coaching choices, not medical advice.

## How to work on it
- Explain a change to the training rules and get a yes before building it. Small wording fixes can go straight in.
- Test, raise the version number in both places, and push to a branch. Merge to `master` only after Richard says so, because that publishes it.
- If the runner can decide something, suggest it and let them choose. The app doesn't switch things on its own.
- Write for a new runner: plain words, no jargon, and the reason in one line.

## How runs are written
- **Plans are in minutes.** Time and effort are what the body responds to, and a mile-based plan asks much more of slower runners. Runners can enter their current running in miles.
- **Runners training for a half marathon, marathon, or 50K can have the plan written in miles.** It's the same plan: the app builds it in minutes, then turns each run into miles at their easy pace. The estimated time is next to the miles, so a runner can tell when the pace they entered is off.
  - Minutes are preselected, and plans made before this stay in minutes.
  - **5K, 10K, and 10-mile plans are in minutes only.** Those runs are short, so rounding changes them too much.
  - **Whole miles.** Half miles were tried first and turned down.
  - Long runs round down, and go up one mile at a time. For a slower runner, a mile can be more than the usual 10 minutes, so some weeks repeat a distance.
  - Easy runs make up for the rounding, so the week's total stays close.
  - Run/walk days and speed workouts stay in minutes.
- **Turned down: plans built in miles, adding a mile a week.** A mile is 8 minutes for one runner and 15 for another, it would build too fast, and every rule would need a second version.
- **Run/walk days give an interval count,** such as "14 × 30 sec run with 1 min walk," so it can go into a watch. The miles include the walk breaks, at 20 minutes a mile.
  - **Every total matches the intervals.** 41 × 3 min run with 1 min walk is 164 minutes, so the long run says 2 h 44 min, not the 2 h 45 min the plan was built from. The training rules still use the planned minutes.
  - **Walks before and after a run are only in the 12-week program.** The app used to add 5 minutes on each side of every run/walk day, which gave a long run three different times on one screen.
- **The app picks cross-training minutes** from that week's running.

## How plans build
- **Long runs grow 5 minutes at a time up to 1 h 30 min, then by 10 minutes or 10%.** It's the same rule everywhere: base weeks, race plans, and any distance.
  - It used to change at 50 minutes. That pushed hardest when a runner was least trained: going from 50 minutes to an hour is a 20% jump.
  - The cost is time. Building a base takes longer, and a short 5K, 10K, or 10-mile plan can peak lower. The app warns when a long run ends up short.
  - Because of it, a 10-mile plan went from 12 weeks to 15, unless the long run is already an hour. A 5K long run of 45 minutes is enough not to warn about, down from an hour.
  - Turned down: using the old rule as a backup when time is short. The rule should be consistent.
- **The long run should be about half of the week at most.** It used to reach 55% on a three-day half marathon plan and 54% on a four-day marathon plan. The other runs get longer first, up to an average of 75 minutes. The app warns past 55%, because a few weeks just over half are normal while the other runs catch up.
- **Easy weeks come every fourth week, and the runner can pick every third.** It doesn't ask for an age, because recovery differs from person to person.
- **Never more than three weeks in a row without an easy week,** counting race weeks. They used to be counted only back from the goal, so a plan could open with up to six weeks in a row. The cost is a little building time: a 14-week half now peaks at 1 h 50 min instead of 2 h for a typical runner. The 10-mile plan went from 15 weeks to 16 to make up for it.
  - The 12-week program keeps its own weeks, without easy ones, because it grows so gently. The count starts after it.
- **An easy week moves off a long C race too, when there's room.** In random seasons, about 8% had an easy week with a C race longer than its long run, so it wasn't a rest. It's a preference, not a rule, because a full race calendar can't always fit it.
- **A race in the last week before the goal takes the long run the day before.** The plan used to keep both, such as a 90-minute run on Saturday and a half marathon on Sunday. The days after it are lighter, too.
- **An easy week comes before a B race, not on it.** The race takes the long run's place, so an easy week on top of it wasn't a rest from long efforts. After the 12-week program, a runner with a B race in week 17 went eight weeks without a shorter long run. A B race of 10 miles or more already had its own lighter week before it.
- **Speed workouts get shorter in the taper,** 60 minutes and then 50. A marathon plan used to keep its longest one, 80 minutes, in the first taper week.
- **The long run has a cap:** 1 h 15 min for a 5K, 1 h 30 min for a 10K, and 1 h 45 min for 10 miles, at any pace. Past that, the extra recovery usually costs more than the run adds.
- **Half marathon: 2 h, or up to 2 h 30 min to reach 10 miles.** At 14:00 a mile, 2 hours is only 8 miles.
- **Marathon: 20 miles or 3 h 30 min, whichever comes first, or up to 4 h to reach 16 miles.** The first step says so, because many runners expect 20 miles.
  - It used to be 3 h at any pace. That left a 14:00 runner at about 13 miles, so race day was double the longest run. In a [study of 5,205 runners](https://pmc.ncbi.nlm.nih.gov/articles/PMC12421110), running more than double the longest run of the last 30 days came with the biggest jump in injury risk.
  - Why 16: in a [study of 441 marathoners](https://pmc.ncbi.nlm.nih.gov/articles/PMC7496388), a longest run under 25 km (15.5 miles) went with slower finishes, though not with more injuries.
  - Why not 20 for everyone: at 14:00 a mile, that's 4 h 40 min. The 4-hour limit is a judgment call. Runs that long practice the race-day walk breaks.
  - It takes about 20 weeks, or 22 for the slowest runners.
  - When the longest run is over 3 hours, the week before it is an easy one. Otherwise the three longest runs were on back-to-back weekends, right before the taper.
- **An hour of running is enough for a 10K at any pace.** Same reasoning as the marathon cap.
- **Speed work starts after the base weeks,** at four days a week, without walk breaks. Steps go up one at a time, even when a race cancels one. Long plans add light speed work every other week once the runner is ready.
- **5K speed workouts are all hard, and the 10K keeps its mix.** Comfortably hard is roughly the effort a runner can hold for an hour. At 12:00 a mile, a 5K takes about 35 minutes, so it's raced harder than that, and a 10K takes about 1 h 15 min, so it's close to it. The 5K used to alternate the two kinds, and an 8-week plan never got past 2 min hard repeats. Now it reaches 3 min. This is a judgment call.
  - Turned down: all hard for the 10K too. The runner wouldn't practice anything close to race effort.
  - Turned down: Yasso 800s. Ten of them at a 5-hour goal is 50 minutes of hard running, and they need a goal time, which the app doesn't ask for.
- **A 10-mile plan uses the half marathon's speed workouts,** all comfortably hard. It used to share the 10K's mix of hard and comfortably hard, but at 12:00 a mile, 10 miles takes 2 hours, much closer to a half than a 10K. This is a judgment call. I didn't find a study that compares workouts for a 10-mile race.
- **Hard workouts with 1 or 2 min repeats can be run on hills.** It's a note, not a setting, so the runner picks on the day and the plan doesn't change.
  - Six weeks of hard uphill intervals helped 5K times in a [study of 20 runners](https://pubmed.ncbi.nlm.nih.gov/23538293/), but they were well trained, so hills are offered as an equal choice.
  - Not for 3 or 4 min repeats, because few hills are long enough and the easy part is too short to get back down. Not for comfortably hard or marathon effort, because those are meant to be steady. These limits are a judgment call.
- **Finished weeks never change.** Edits rebuild from the current week on.

## The base before a longer race
- **A half marathon, marathon, or 50K plan needs a base first, in both time and miles.** Starting too low means bigger jumps from week to week, and slower runners don't reach their longest run.
  - Half marathon: 2 h and 10 miles a week, with a long run of 1 h and 4 miles
  - Marathon: 3 h and 15 miles a week, with a long run of 1 h 30 min and 6 miles
  - 50K: 4 h and 20 miles a week, with a long run of 1 h 45 min and 8 miles
- **If there's time, the plan starts with weeks that build the base.** They follow the usual growth limits, with easy weeks and no speed work.
- **If there isn't time, the app won't build it,** and says the earliest it could work. After the base, a half needs at least 12 weeks (15 at a pace slower than 12:00 a mile), a marathon 16, and a 50K 18. This is one of the few things the runner can't override.
- **From zero, a half marathon starts with the 12-week program,** which ends at an hour of running. The whole plan is about 26 weeks.
- **It's checked for a new plan or a new goal race.** Plans already under way aren't stopped.
- **The second of two goal races is checked too,** from where training picks up after the first. Otherwise a 10K followed by a marathon would get around it.

## Races
- **A, B, and C.** The plan builds to an A race. A B race gets a short taper and recovery. A C race counts toward the long run and is run relaxed.
- **Two A races at most,** with a minimum gap. Once both have passed, the older one makes room for another.
- **Every race gets its own race plan.**
- **A long run counts toward being ready for six weeks.** It was 30 days, so a tune-up half three or four weeks before a marathon hid the longest training run, and every runner got walk breaks. If the runner missed training since then, only the last 30 days count.
- **Two races on one day aren't allowed.** Races that are close together get a warning, not a block.
- **C is a good choice for a race soon after starting from zero.** Lungs come back faster than tendons do.
- **After a B race of 5 to 10 miles,** three lighter days.
- **Turned down: choosing races from a list in the app.**
- **Turned down for now: light speed work for three-day runners.**

## Running days
- **Three days: Tuesday, Thursday, and Saturday,** with cross-training on Monday after lifting.
- **Four days: Monday, Wednesday, Thursday, and Saturday,** with cross-training on Tuesday. Never more than two running days in a row, and the day before the long run is a full rest day.
- **Five days: Tuesday, Wednesday, Thursday, Saturday, and Sunday,** with cross-training on Monday and rest on Friday.
- **Moving the long run moves the running day.** Before, picking Sunday kept Saturday too, which added a running day.
- **The app preselects three or four, never five.** Five is for people who already run five days, or have handled four well.
- **Speed work waits four weeks after a fourth day is added,** so the two don't start together. It's the same wait that light speed work already had. The number is a judgment call.
- **A fourth day is added in an easy week.** The runner's legs are freshest then, and not much is lost if it goes badly. Turned down: any week without a race, for a goal of 10 miles or more. With an easy week at least every fourth week, there's one soon enough.
  - Not the week before a B race. That week is for freshening up, and if something feels off, the runner couldn't tell if it was the new day or the race.
  - The weeks to the goal are training weeks, counting race week. Counting days ruled out an easy week that was two days short.
- **A fourth day can be planned ahead.** The year is built as if it happens, and the app asks when that week comes: start it, not yet, or stay at three.
  - The app checks the date each time it opens, because an update can move the easy weeks. It moves without asking, because nothing starts until the runner says yes that week, but a note says it moved.
  - It moves to the closest good week, earlier or later. It used to look only later, which skipped a better week that was just before.
- **A slow marathoner on four days gets a suggestion to add a fifth,** when the race would take more than 4 1/2 hours at easy pace. It helps more than a longer long run. It's never required.

## Starting from zero
- **A 5K or 10K starts with the 12-week Beginner Runner Program, run for run.** The app used to take 14 weeks and build to 75 minutes, which was too much for a first 5K and didn't match the web page. The two have to match.
- **Every run in the program is an easy run.** The app used to call the third one a long run, even at 20 minutes. The app doesn't show a longest run for those weeks either, because the minutes include walk breaks: 40 min, a 2 min walk, and 10 min isn't a 52 min run. For the same reason, the week's total is called Run/walk in any week with walk breaks. The first long run comes after the program.
- **It's three running days, even for someone who wants four.** They add the fourth after the program. The app's own run/walk steps made the long run longer and the stretches longer at the same time, so long runs went from 20-minute stretches one week to over an hour without a break the next. The program holds the long run steady while the stretches catch up.
- **A 10-mile starts with it too, with at least 14 weeks.** The first 20 weeks of a longer plan have the same long runs as a half marathon, so a new runner can start before choosing.
- **The program is an exception to the 5-minute rule.** Three of its long runs grow by more: weeks 6, 7, and 12. Most of them have walk breaks, and changing them would mean the app no longer matches the web page.
- **Someone who already uses run/walk keeps it by default.** They race the way they train. They can choose to build to continuous instead. Before, the app took the breaks away by itself, and a marathoner could go from 20-minute stretches to 2 h 30 min without a break.
- **Turned down: only adding longer steps before the walk breaks end.** It smoothed the last jump but left the cause. Steps of 30 and 40 minutes are still there for someone who chooses to build to continuous.
- **After a 40-minute stretch, walk breaks end.** The program does the same. Turned down: a 50-minute step, and keeping a break every 50 minutes on very long runs. Past that point, more breaks aren't necessary.
- **Be able to walk comfortably for 30 minutes first.**
- **If the race is later than 12 weeks,** the program comes first. For a 5K, the long run then stops at 45 minutes.
- **No marathon or 50K from zero** without building up first. A marathon needs a real race date, with enough time to build a base. A 50K is refused.

## Training without a race
- The runner picks a distance, and the app picks a goal day with enough time to build up. It can be moved, and a real A race takes its place.
- Up to the marathon. A 50K needs a race.

## The 50K
It's a marathon plan with a longer long run, plus runs on tired legs the day after the long run.
- **For a first 50K only.** Longer ultras need a different plan.
- **The long run stops at 22 miles or 4 hours,** whichever comes first. It was 20 miles until the marathon got a 20-mile limit, and a 50K should go a little farther. It stays at 4 hours because the tired-legs run adds up to 90 minutes the next day. Runners who won't get far in 4 hours are told to check the cutoff times.
- **Tired-legs runs go on the day after the long run,** whichever day that is. With a Sunday long run, it's Saturday instead, since most people work on Monday.
- **On four days, it's added three times,** about nine, seven, and four weeks out, at 45, 60, and 90 minutes. A runner new to five days shouldn't add one every week while building to 4 hours.
- **On the standard five-day week, the Sunday run is the tired-legs run,** and it gets longer in those same weeks. Don't tell a five-day runner to drop to four.
- **On another five-day week,** one weekday run comes off in those weeks.
- **The longest Saturday and longest Sunday are never in the same week.** Those weeks have no speed work, there's no running the day after, and lifting that day is half the sets.
- **The minutes and the 15% for trail miles are estimates.** Change them if a real plan shows better ones.

## The app
- **The name says what it does.** It was Training Plan until version 49, which sounded like a web page. Run Log was turned down because the app didn't record runs then. Since version 65 it logs minutes or miles, but it's still a plan first. The old address has to keep working.
- **The user guide is short.** It covers what a runner needs in order to use the plan, in about a dozen topics. The full rules are in the README, and the guide links to them.
- **It updates itself,** checking at most once an hour, and asks first if something would be lost.
- **After an update, it checks the saved races** against the current rules. If they'd build a different plan, it offers a rebuild and shows the plan now and the rebuilt plan side by side. The rows go in the order things happen, so the next race comes before the goal race. It never changes the plan by itself, even for a rule that would refuse a new race. The runner is already training for it, so they decide. When the saved plan would still get them ready, the card says that too. Turned down: staying quiet in that case, because it hid a rebuild the runner would have wanted.
- **Runs are logged in one tap.** A check mark means it went as planned, and the runner only types a number when it didn't. A check mark alone couldn't tell a 60-minute run from a 30-minute one.
- **Notes are for the runner, and the plan never reads them.** They go on runs and races, for today and past days, skipped or not. Future days don't have the link, because the week is already a long scroll. Strength notes belong in the Strength Log.
- **Race plans use logged runs,** so they don't tell someone who missed the training that they're ready. Someone who never logs isn't treated as having missed everything.
- **Missed minutes are never made up.** They aren't added to later runs. When enough of them add up, the plan starts from what the runner did and builds from there.
- **Logging is optional, and there's no setting to turn it off.** Not using it does the same thing. The app never tells someone who doesn't log that they missed runs. It asks them instead.
- **The longer the break, the bigger the step back:** 75%, 60%, and 50% after two, three, and four weeks. After five, it's better to start from what the runner can do now.
- **Quiet means quiet only while they're running.** Someone who adjusted after a week of flu and stayed sick got a long run that ignored the second week off.
- **After three weeks with no check-offs, the app asks.** Before, it assumed the runner had stopped logging and kept training. Someone hurt for a month got no warning, and a race plan that said they were ready.
- **There are two checks, because one isn't enough.** Someone who cuts every long run in half can still log more than 80% of their time.
- **The long-run check is a percentage of the run, 20%.** Turned down: a fixed 10 minutes, which is a big jump from a 40-minute run and a small one from 2 hours. Also turned down: 10% and 15%, which ask too often after one missed run, and 25%, which would let someone go from 2 h 30 min to 3 h 7 min.
- **Someone regaining fitness still grows by 5 minutes a week.** Allowing 10 would only raise the longest run by about 10 minutes.
- **The Strength Log is optional.** Turning it off only hides the links.
- **The first screen asks "What are you training for?"** On Android the install card comes after it. On an iPhone it comes first, because a plan started in Safari doesn't carry over.
- **The menu has three groups: Follow, Change my plan, and App.** Races and Race plans were easy to mix up, so they're now My races and Race day. Current running became Running and strength, because the strength program is there too. Turned down: putting race-day plans on the My races page, which would mix a page to read on race morning with one that rebuilds the plan, and a tab bar at the bottom, where setup and editing already have their buttons.
