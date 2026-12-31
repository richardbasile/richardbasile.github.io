// The training rules in Run Plan. Run with: node tests/run-plan-engine.test.js
const fs = require('fs'), path = require('path'), {test} = require('node:test'), A = require('node:assert/strict');
const {ROOT, START, load, random, copy, config, race, runner} = require('./engine.js');
const E = load();
const flat = weeks => weeks.flatMap(w => w.days), items = weeks => flat(weeks).flatMap(d => d.it);
const isRun = i => E.RUNS.includes(i.t);
// Written out here on purpose, so changing the rule in the app fails the test.
const longest30 = min => Math.floor(Math.max(min * 1.1, min + (min < 90 ? 5 : 10)) / 5 + 1e-9) * 5;

test('the 12-week program matches the Beginner Runner Program page, run for run', () => {
  const html = fs.readFileSync(path.join(ROOT, 'beginner-runner-program.html'), 'utf8');
  for (const [key, panel, mi] of [[5, 'panel-5k', 3.107], [10, 'panel-10k', 6.214]]) {
    const part = html.slice(html.indexOf(`id="${panel}"`));
    const rows = [...part.slice(0, part.indexOf('</table>')).matchAll(/<tr>\s*<td>(\d+)<\/td>([\s\S]*?)<\/tr>/g)];
    A.equal(rows.length, 12);
    const plan = E.generate(config(E, {vol: 0, long: 0, rw: 0, lay: E.suggest('hv', 3), races: [race(E, 12, mi, {nr: 1})]})).weeks;
    rows.forEach((row, w) => [...row[2].matchAll(/<strong>([\s\S]*?)<\/strong>([\s\S]*?)<\/td>/g)].forEach((cell, d) => {
      const text = cell[1].replace(/\s+/g, ' ').toLowerCase(), min = (v, unit) => unit === 's' ? v / 60 : +v;
      const want = [...text.matchAll(/(\d+)x \((\d+)(s|m) run, (\d+)m walk\)/g)].map(m => [+m[1], min(m[2], m[3]), +m[4]]);
      const rest = [...text.replace(/\d+x \([^)]*\)/g, '').matchAll(/(\d+)m (run|continuous|walk)/g)];
      rest.forEach((m, i) => { if (m[2] !== 'walk') want.push([1, +m[1], rest[i + 1]?.[2] === 'walk' ? +rest[i + 1][1] : 0]); });
      A.deepEqual(E.START[key][w][d], want, `${key}K week ${w + 1} day ${d + 1}`);
      const item = plan[w].days[[1, 3, 5][d]].it.find(i => i.iv || i.gr), walk = +/(\d+)\s*min/.exec(cell[2].replace(/<[^>]+>/g, ' '))[1];
      A.equal(item.gr ? 5 : item.wu, walk, `${key}K week ${w + 1} day ${d + 1} walk`);
    }));
  }
});

test('random plans follow the basic rules', () => {
  const r = random(3);
  for (let n = 0; n < 1500; n++) {
    const c = runner(E, r), before = JSON.stringify(c), {weeks, warn} = E.generate(c), all = flat(weeks), why = JSON.stringify(c);
    A.equal(JSON.stringify(c), before, 'building a plan must not change its settings');
    A(!/NaN|undefined/.test(JSON.stringify(weeks) + warn), why);
    all.forEach((d, i) => A.equal(d.date, E.addD(START, i)));
    for (const x of c.races) A.equal(all.find(d => d.date === x.date).it.filter(i => i.t === 'race' && i.n === x.name).length, 1, `${x.name} is missing: ${why}`);
    for (const i of items(weeks)) if (i.m != null) A(i.m > 0, why);
    all.forEach((d, i) => { // a long run grows by 10% or 10 minutes at most over the last 30 days
      const long = d.it.find(x => x.t === 'long');
      if (!long || i < 30 || weeks[Math.floor(i / 7)].phase === 'recover' || long.iv) return;
      const longest = Math.max(...all.slice(i - 30, i).flatMap(x => x.it).filter(x => isRun(x) || x.t === 'race').map(x => x.lr || x.m));
      A(long.m <= longest30(longest), `${d.date}: ${longest} to ${long.m}. ${why}`);
    });
  }
});

test('finished weeks never change when a plan is rebuilt, and a saved plan can be read back', () => {
  const r = random(5);
  for (let n = 0; n < 150; n++) {
    let plan = {v: 1, cfg: runner(E, r), frozen: [], done: {}};
    const length = E.allWeeks(plan).weeks.length;
    for (let w = 0; w < length + 3; w += 1 + r.int(4)) {
      const today = E.addD(START, 7 * w + r.int(7)), done = E.allWeeks(plan).weeks.filter(x => x.start < E.monday(today)).map(x => JSON.stringify(x.days));
      plan = E.anchor(copy(plan), today);
      const now = E.allWeeks(plan).weeks;
      done.forEach((x, i) => A.equal(JSON.stringify(now[i].days), x));
      const back = E.clean(copy(plan));
      A(back, 'saved plan was rejected on ' + today);
      A.equal(JSON.stringify(E.allWeeks(back).weeks), JSON.stringify(now));
    }
  }
});

test('speed workouts move up one step at a time', () => {
  const r = random(11);
  for (let n = 0; n < 600; n++) {
    const c = runner(E, r, {lay: E.suggest('hv', r.pick([4, 5])), prog: 'hv', lvl: 'p2'}), top = {};
    for (const i of items(E.generate(c).weeks)) if (i.t === 'speed') { A(i.i <= (top[i.k] ?? -1) + 1, JSON.stringify(c)); top[i.k] = Math.max(top[i.k] ?? -1, i.i); }
  }
});

test('each distance up to a half has its own kind of speed workouts', () => {
  const kinds = mi => items(E.generate(config(E, {races: [race(E, 16, mi)]})).weeks).filter(i => i.t === 'speed').map(i => i.k);
  for (const mi of [10, 13.109]) { const k = kinds(mi); A(k.length > 3, mi + ' mi has speed workouts'); A(k.every(x => x === 'T'), mi + ' mi: ' + k); }
  A(kinds(3.107).length > 3 && kinds(3.107).every(x => x === 'I'), '5K: all hard, ' + kinds(3.107)); A.deepEqual([...new Set(kinds(6.214))].sort(), ['I', 'T'], 'a 10K has both kinds');
  const five = items(E.generate(config(E, {races: [race(E, 8, 3.107)]})).weeks).filter(i => i.t === 'speed'); A(five.some(i => i.d.includes('5 × 3 min hard')), 'an 8-week 5K plan reaches 3 min repeats');
});

test('a goal without a race gets a sensible day', () => {
  const weeks = (o, mi) => E.diff(START, E.monday(E.goalDay(config(E, o), mi))) / 7 + 1, zero = {vol: 0, long: 0, rw: 0, lay: E.suggest('bw', 3)};
  A.deepEqual([3.107, 6.214].map(mi => weeks(zero, mi)), [12, 12]);
  A(weeks(zero, 13.109) >= 20);
  A.deepEqual([3.107, 6.214, 13.109, 26.219].map(mi => weeks({vol: 165, long: 60}, mi)), [8, 10, 14, 23]);
});

test('from zero: the program comes first, and a later 5K keeps the long run at 45 minutes', () => {
  const plan = (week, mi, o) => E.generate(config(E, {vol: 0, long: 0, rw: 0, lay: E.suggest('hv', 3), races: [race(E, week, mi)], ...o})).weeks;
  A.equal(plan(18, 3.107).filter(w => w.phase === 'start').length, 12);
  A.equal(Math.max(...plan(18, 3.107).map(w => w.long)), 45);
  A.equal(Math.max(...plan(24, 6.214).map(w => w.long)), 90);
  A.equal(plan(11, 3.107).filter(w => w.phase === 'start').length, 0, 'too soon for the program');
  A.equal(plan(18, 3.107, {rw: 3}).filter(w => w.phase === 'start').length, 0, 'a longer interval skips it');
  A.equal(plan(24, 13.109).filter(w => w.phase === 'start').length, 0, 'a half needs the base check');
  A.equal(plan(13, 10).filter(w => w.phase === 'start').length, 0, 'too soon for the program and then a 10-mile plan'); A.equal(plan(14, 10).filter(w => w.phase === 'start').length, 12);
  const ten = plan(22, 10), half = plan(26, 13.109, {races: [race(E, 26, 13.109, {bq: 1})]});
  A.deepEqual(ten.slice(0, 12).map(w => w.days), half.slice(0, 12).map(w => w.days), 'a 10-mile and a half have the same 12 weeks');
  A.deepEqual(ten.slice(0, 20).map(w => w.long), half.slice(0, 20).map(w => w.long), 'and the same long runs through week 20');
  A.equal(Math.max(...ten.map(w => w.long)), 90);
});

test('an hour of running is enough for a 10K at any pace', () => {
  for (const pace of [9, 12, 15]) {
    const c = config(E, {pace, vol: 0, long: 0, rw: 0, lay: E.suggest('hv', 3), races: [race(E, 13, 6.214)]});
    A.equal(E.racePlan(c, E.generate(c).weeks, c.races[0]).walk, null);
  }
});

test('the long run stops at its cap', () => {
  for (const [mi, cap] of [[3.107, 75], [6.214, 90], [10, 105], [13.109, 120], [26.219, 210]])
    A.equal(E.generate(config(E, {vol: 240, long: 60, races: [race(E, 40, mi)]})).top, cap);
  const top = (mi, pace) => E.generate(config(E, {vol: 240, long: 60, pace, races: [race(E, 40, mi)]})).top;
  A.deepEqual([8, 12, 13, 14, 15, 17].map(p => top(13.109, p)), [120, 120, 130, 140, 150, 150]); // 2 hours, or 10 miles in up to 2 1/2
  A.deepEqual([8, 9, 10, 12, 13, 14, 15, 17].map(p => top(26.219, p)), [160, 180, 200, 210, 210, 225, 240, 240]); // 20 miles or 3 1/2 hours, or 16 miles in up to 4
  for (const [pace, cap] of [[8, 180], [10, 220], [12, 240], [15, 240]]) // 22 miles or 4 hours
    A.equal(E.generate(config(E, {vol: 240, long: 90, pace, races: [race(E, 28, 31.069)]})).top, cap);
});

test('marathon: an easy week before the longest run, when that run is over 3 hours', () => {
  for (const by of [undefined, 'mi']) for (const pace of [8, 9, 10, 12, 14, 15]) for (const n of [18, 20, 24]) {
    const weeks = E.generate(config(E, {by, vol: 200, long: 90, pace, races: [race(E, n, 26.219)]})).weeks, top = n - 4, why = `pace ${pace}, ${n} weeks`; // the longest run is three weeks before race week
    A.equal(weeks[top].long, Math.max(...weeks.map(w => w.long)), why);
    A.equal(weeks[top - 1].cut, pace > 9, why);
    if (pace > 9) A(weeks[top - 1].long <= weeks[top - 2].long * .75, why);
    for (let i = 6; i < n; i++) // a plan can open with up to five weeks before its first easy one
      A(weeks.slice(i - 4, i).some(w => w.cut || w.phase !== 'base' && w.phase !== 'build'), 'never more than three hard weeks in a row: ' + why);
  }
});

test('a base comes first for a half marathon or longer', () => {
  const r = random(31), need = {13.109: [120, 10, 60, 4, 12], 26.219: [180, 15, 90, 6, 16], 31.069: [240, 20, 105, 8, 18]}; // minutes and miles a week, minutes and miles for the long run, fewest weeks after
  let built = 0, refused = 0;
  for (let n = 0; n < 900; n++) {
    const mi = r.pick([13.109, 26.219, 31.069]), [v, vm, l, lm, min] = need[mi], vol = r.pick([60, 90, 120, 150, 180, 240]), weeks = r.pick([16, 20, 24, 30, 40]);
    const c = config(E, {vol, long: Math.round(vol * r.pick([.35, .5])), pace: r.pick([8, 10, 12, 14, 15]), lay: E.suggest('hv', r.pick([3, 4, 5])), by: r.pick([undefined, 'mi']), races: [race(E, weeks, mi, {bq: 1})]}), why = JSON.stringify(c);
    const V = Math.max(v, vm * c.pace), L = Math.max(l, lm * c.pace), g = E.generate(copy(c)), prep = g.weeks.filter(w => w.phase === 'prep'), met = c.vol >= V - 2.5 && c.long >= L - 5;
    if (c.vol >= V && c.long >= L + 5) A.equal(prep.length, 0, 'no extra weeks for someone who has the base: ' + why);
    if (!met) A(prep.length || g.thin, why);
    if (g.thin) { refused++; A(g.thin.from > E.monday(c.races[0].date), 'the date it suggests is later: ' + why); continue; }
    if (!prep.length) continue;
    built++;
    const last = prep[prep.length - 1].st;
    A(last.V >= V - 2.5 && last.L >= L - 2.5, 'the base is there when the plan starts: ' + why);
    A(weeks - prep.length >= min, why);
    A(!items(prep).some(i => i.t === 'speed'), 'no speed work yet');
    A(!g.weeks.slice(prep.length).some(w => w.phase === 'prep'), 'the base weeks come first');
    // rebuilt partway through, it stays the same plan
    const at = r.int(weeks - 3) + 1, plan = E.anchor({v: 1, cfg: copy(c), frozen: [], done: {}}, E.addD(START, 7 * at)), again = E.allWeeks(E.clean(copy(plan))).weeks;
    A.deepEqual(again.map(w => w.phase), g.weeks.map(w => w.phase), why);
    again.forEach((w, i) => A(Math.abs(w.long - g.weeks[i].long) <= 10, `week ${i + 1}: ${g.weeks[i].long} to ${w.long}. ${why}`));
  }
  A(built > 200 && refused > 100, `${built} built, ${refused} refused`);
  const zero = {vol: 0, long: 0, rw: 0, lay: E.suggest('bw', 3)}, phases = E.generate(config(E, {...zero, races: [race(E, 28, 13.109, {bq: 1})]})).weeks.map(w => w.phase);
  A.equal(phases.filter(p => p === 'start').length, 12, 'from zero, a half starts with the 12-week program');
  A.equal(E.diff(START, E.monday(E.goalDay(config(E, zero), 13.109, 1))) / 7 + 1, 26, 'and takes 26 weeks');
  const two = E.generate(config(E, {vol: 90, long: 40, races: [race(E, 12, 6.214), race(E, 30, 13.109, {name: 'Second'})]}));
  A(!two.thin && !two.weeks.some(w => w.phase === 'prep'), 'a race without the mark is not checked');
  const second = (week, first, mi, o) => E.generate(config(E, {vol: 120, long: 45, ...o, races: [race(E, 12, first, {name: 'First', ...(first > 10.5 ? {bq: 1} : {})}), race(E, week, mi, {name: 'Second', bq: 1})]}));
  A.equal(second(24, 6.214, 26.219).thin?.name, 'Second', 'a marathon 12 weeks after a 10K is refused');
  const ok = second(44, 6.214, 26.219), at = ok.weeks.findIndex(w => w.phase === 'prep');
  A(!ok.thin && at > 12, 'with enough time, the base weeks come after recovery from the first race'); A.equal(ok.weeks[at - 1].phase, 'recover');
  const same = second(32, 13.109, 13.109, {vol: 200, long: 90}); A(!same.thin && !same.weeks.some(w => w.phase === 'prep'), 'a runner who has the base goes straight on');
});

test('the long run grows 5 minutes at a time until 1 h 30 min, while a base is built and after', () => {
  for (const [mi, n, vol, long] of [[3.107, 12, 60, 20], [6.214, 14, 90, 30], [13.109, 30, 80, 30], [26.219, 36, 90, 40], [26.219, 30, 150, 60]]) {
    const weeks = E.generate(config(E, {vol, long, races: [race(E, n, mi, mi > 10.5 ? {bq: 1} : {})]})).weeks; let top = long;
    for (const w of weeks.filter(w => !w.cut && w.phase !== 'taper' && w.phase !== 'recover')) { if (top < 90) A(w.long - top <= 5, `${mi} mi: ${top} to ${w.long}`); top = Math.max(top, w.long); }
  }
  for (const [pace, min] of [[8, 12], [12, 12], [13, 15], [15, 15]]) { // the shortest half marathon plan still gets close to its longest run
    A.equal(E.baseFor({pace}, 13.109).min, min);
    for (let n = 16; n < 30; n++) { const g = E.generate(config(E, {pace, vol: 90, long: 40, races: [race(E, n, 13.109, {bq: 1})]})); if (!g.thin) A(g.top >= E.clsFor({pace})(13.109).low, `pace ${pace}, ${n} weeks: ${g.top}`); }
  }
});

test('the recommended length gets a typical runner far enough', () => {
  const start = {'5K': [[60, 20], [90, 30]], '10K': [[90, 30], [120, 40]], '10-mile': [[120, 40], [150, 60]], 'half marathon': [[165, 60]], marathon: [[200, 90]], '50K': [[270, 120]]};
  for (const [mi, name] of [[3.107, '5K'], [6.214, '10K'], [10, '10-mile'], [13.109, 'half marathon'], [26.219, 'marathon'], [31.069, '50K']]) for (const [vol, long] of start[name]) for (const pace of [10, 12, 13]) {
    const n = E.clsFor({pace, long})(mi).ideal, g = E.generate(config(E, {vol, long, pace, races: [race(E, n, mi)]}));
    A(!g.warn.some(w => /only time to build|I’d want about \d+ for/.test(w)), `${name} from ${vol}/${long} at ${pace}, ${n} weeks: ${g.warn}`);
  }
});

test('run/walk: stretches build to 40 minutes before the walk breaks end, and breaks stay when the runner keeps them', () => {
  const longest = (i, L = E.LADDER) => i.rw != null && L[i.rw] ? Math.min(i.m, L[i.rw][0]) : i.m; // minutes without a break
  for (const [vol, long, rw, mi, n] of [[0, 0, 0, 6.214, 11], [100, 40, 4, 6.214, 14], [150, 60, 6, 13.109, 18], [200, 90, 4, 26.219, 22], [200, 90, 8, 26.219, 24]]) {
    const c = config(E, {vol, long, rw, races: [race(E, n, mi)]}), why = `${long} min long run, step ${rw}, ${mi} mi`; let top = 0;
    for (const w of E.generate(c).weeks) for (const i of items([w]).filter(i => i.t === 'long')) {
      if (top) A(top >= 40 || longest(i) <= Math.max(top + 10, 20), `${why}: ${top} to ${longest(i)}`); // after 40 minutes, no more walk breaks
      top = Math.max(top, longest(i));
    }
    const kept = E.generate({...copy(c), rwk: true}).weeks;
    A(items(kept).filter(i => isRun(i)).every(i => i.rw === rw), why + ': keeps the same interval'); A(!items(kept).some(i => i.t === 'speed'));
    A.deepEqual(kept.map(w => w.long), E.generate(c).weeks.map(w => w.long), why + ': the long runs are as long either way');
  }
  const old = {v: 1, cfg: config(E, {rw: null, lr: 9, races: [race(E, 14, 13.109)]}), frozen: [], done: {}}; delete old.cfg.rs; // saved when there were 9 steps
  A.equal(E.clean(copy(old)).cfg.lr, E.LADDER.length, 'a plan that was past the last step still is'); A.equal(E.clean(E.clean(copy(old))).cfg.lr, E.LADDER.length);
  A.equal(E.clean({...copy(old), cfg: {...copy(old.cfg), rs: 2}}).cfg.lr, 9, 'a new plan on step 9 stays there');
});

test('from zero: a fourth day can start in the first easy week after the program', () => {
  for (const [mi, n] of [[6.214, 28], [13.109, 28], [26.219, 40]]) {
    const c = config(E, {vol: 0, long: 0, rw: 0, lay: E.suggest('hv', 3), races: [race(E, n, mi, mi > 10.5 ? {bq: 1} : {})]}), first = E.goodWeeks({cfg: c, frozen: []}, E.addD(START, 7))[0], at = E.diff(START, first) / 7;
    A(at >= 12 && at < 20, `${mi} mi: week ${at + 1}`); A(E.diff(first, E.monday(c.races[0].date)) >= 49, 'eight weeks, counting race week');
    const weeks = E.generate({...c, next: {from: first, lay: E.suggest('hv', 4)}}).weeks, days = w => w.days.filter(d => d.it.some(i => isRun(i) && !i.sw)).length;
    A.equal(weeks.filter(w => w.phase === 'start').length, 12); A.equal(days(weeks[at - 1]), 3); A.equal(days(weeks[at]), 4);
  }
});

test('an easy week comes before a shorter B race, not on it', () => {
  const on = (name, date, mi, pri) => ({name, date, mi, pri, ...(pri === 'A' ? {bq: 1} : {})});
  const c = config(E, {start: '2026-12-28', vol: 0, long: 0, rw: 0, lay: E.suggest('hv', 3), races: [on('Quarter', '2027-04-24', 6.55, 'B'), on('10K', '2027-06-12', 6.214, 'C'), on('Summer', '2027-06-26', 13.109, 'A'), on('Fall', '2027-11-13', 13.109, 'A')]});
  const weeks = E.generate(copy(c)).weeks, at = d => weeks.find(w => w.start === d);
  A(at('2027-04-12').cut && !at('2027-04-19').cut, 'the week before the race'); A(at('2027-04-12').long < at('2027-04-05').long);
  A.equal(E.goodWeeks({cfg: copy(c), frozen: []}, '2026-12-28')[0], '2027-05-03', 'a fourth day waits for the easy week after the race');
  // rebuilding in race week doesn't make it easy again
  const later = E.allWeeks(E.anchor({cfg: copy(c), frozen: [], done: {}}, '2027-04-19')).weeks.find(w => w.start === '2027-04-19'); A(!later.cut, 'race week after a rebuild');
  const four = E.generate({...copy(c), next: {from: '2027-05-03', lay: E.suggest('hv', 4)}}).weeks, i = four.findIndex(w => w.start === '2027-05-03');
  A(!items(four.slice(i, i + 4)).some(x => x.t === 'speed'), 'speed work waits four weeks'); A(items(four.slice(i + 4, i + 7)).some(x => x.t === 'speed'), 'then it starts');
});

test('50K: tired-legs runs', () => {
  const r = random(9), old5 = {run: [0, 1, 2, 3, 5], long: 5, q: 2, str: [0, 2], core: [1, 3], ess: [1, 3], xt: [4], xtMode: 'cross'};
  for (let n = 0; n < 300; n++) {
    const lay = r.pick([E.suggest('hv', 3), E.suggest('hv', 4), E.suggest('hv', 5), copy(old5)]), shift = r.int(7); // the same week, moved to other days
    if (r.chance(.5)) { const m = d => (d + shift) % 7; for (const k of ['run', 'str', 'core', 'ess', 'xt']) lay[k] = lay[k].map(m).sort((a, b) => a - b); lay.long = m(lay.long); if (lay.q >= 0) lay.q = m(lay.q); }
    if (E.checkLayout(lay, 'hv').err.length) continue;
    const c = config(E, {vol: 240, long: 90, pace: r.pick([9, 12, 15]), lay, races: [race(E, r.pick([18, 24, 30]), 31.069, {tr: 1})]}), weeks = E.generate(c).weeks, all = flat(weeks), why = JSON.stringify(lay);
    let longer = 0;
    for (const w of weeks) {
      const i = w.days.findIndex(d => d.it.some(x => x.tl === 1)); if (i < 0) continue;
      longer++;
      const at = E.diff(START, w.days[i].date), long = w.days.findIndex(d => d.it.some(x => x.t === 'long')), sunday = long === 6;
      A.equal(i, sunday ? 5 : long + 1, 'the day after the long run, or Saturday before a Sunday one: ' + why);
      A(!all[at + (sunday ? 2 : 1)].it.some(isRun), 'no running the day after: ' + why);
      A(!w.days.some(d => d.it.some(x => x.t === 'speed')), 'no speed work that week: ' + why);
      A(w.days.some(d => !d.it.length), 'one full rest day: ' + why);
      A(w.days.filter(d => d.it.some(isRun)).length <= 5, 'five running days at most: ' + why);
      A(w.long < E.clsFor(c)(31.069).peak, 'never next to the longest long run: ' + why);
    }
    A.equal(longer, 3, why);
  }
});

test('miles: the same training as a plan in minutes, written in whole miles', () => {
  const r = random(17), minutes = ws => JSON.stringify(items(ws).map(i => [i.t, i.n, i.m, i.rw]));
  let planned = 0, off = 0;
  for (let n = 0; n < 800; n++) {
    const mi = r.pick([3.107, 6.214, 10, 13.109, 26.219, 31.069]), ultra = mi > 27;
    const c = runner(E, r, {pace: 7 + r.int(90) / 10, ...(ultra ? {vol: 240, long: 90, rw: null} : {})}); c.races[0] = race(E, ultra ? 28 : r.pick([14, 20, 28]), mi); c.races = c.races.filter(x => x.date <= c.races[0].date);
    const why = JSON.stringify(c), plain = E.generate(copy(c)).weeks, weeks = E.generate({...copy(c), by: 'mi'}).weeks;
    A.equal(minutes(weeks), minutes(plain), 'the plan itself has to stay the same: ' + why);
    A(!items(plain).some(i => i.dm), 'no miles unless the runner asks');
    if (mi < 10.5) { A(!items(weeks).some(i => i.dm), 'shorter races stay in minutes: ' + why); continue; }
    const seen = c.long ? [{date: E.addD(START, -1), mi: c.long / c.pace}] : [];
    for (const w of weeks) {
      const long = items([w]).find(i => i.t === 'long' && i.dm); let a = 0, b = 0;
      for (const d of w.days) {
        for (const i of d.it) {
          A.equal(!!i.dm, ['run', 'long'].includes(i.t) && i.rw == null && !i.iv, 'only easy and long runs without walk breaks: ' + why);
          if (!i.dm) continue;
          A(Number.isInteger(i.dm) && i.dm > 0); a += i.dt; b += i.m;
          if (long && i.m <= long.m) A(i.dm <= long.dm, 'no easy run is longer than the long run: ' + why);
          if (i !== long || i.m / c.pace < 2) continue;
          A(i.dm <= i.m / c.pace + .16, `${d.date}: longer than planned, ${i.dm} mi for ${i.m} min. ${why}`);
          const longest = Math.max(0, ...seen.filter(x => E.diff(x.date, d.date) <= 30).map(x => x.mi));
          if (longest) A(i.dm <= longest + 1.16, `${d.date}: ${longest} to ${i.dm} mi. ${why}`);
        }
        const m = Math.max(0, ...d.it.filter(i => isRun(i) || i.t === 'race').map(i => (i.dt || i.lr || i.m) / c.pace)); if (m) seen.push({date: d.date, mi: m});
      }
      planned += b; off += Math.abs(a - b);
    }
  }
  A(off / planned < .03, 'a week stays within 3% of its planned time on average');
});

test('miles: only the weeks before a half marathon or longer, when a shorter goal race comes first', () => {
  const weeks = E.generate(config(E, {by: 'mi', races: [race(E, 10, 6.214, {name: 'First'}), race(E, 24, 13.109)]})).weeks, miles = w => items([w]).some(i => i.dm);
  A(!weeks.slice(0, 10).some(miles)); A(weeks.slice(11).some(miles));
});

test('miles: finished weeks keep their miles when the pace or the unit changes', () => {
  const r = random(23);
  for (let n = 0; n < 60; n++) {
    let plan = {v: 1, cfg: runner(E, r, {by: 'mi', races: [race(E, 20, r.pick([13.109, 26.219]))]}), frozen: [], done: {}};
    const today = E.addD(START, 7 * (2 + r.int(5)) + r.int(7)), before = E.allWeeks(plan).weeks, past = before.filter(w => w.start < E.monday(today));
    plan = E.anchor(copy(plan), today);
    A.equal(JSON.stringify(E.allWeeks(E.clean(copy(plan))).weeks), JSON.stringify(E.allWeeks(plan).weeks), 'miles are saved and read back');
    for (const change of [{pace: 14}, {by: undefined}]) {
      const now = E.allWeeks({...plan, cfg: {...plan.cfg, ...change}}).weeks;
      past.forEach((w, i) => A.equal(JSON.stringify(now[i].days), JSON.stringify(w.days)));
      if (!change.pace) A(!items(now.slice(past.length)).some(i => i.dm), 'the weeks ahead go back to minutes');
    }
  }
});

test('the README has the same numbers as the app', () => {
  const text = fs.readFileSync(path.join(ROOT, 'run-plan/README.md'), 'utf8'), rows = name => [...text.matchAll(new RegExp(`^\\| ${name} \\|(.*)\\|$`, 'gmi'))].map(m => m[1].split('|').map(x => x.trim()));
  for (const k of E.CLS) {
    const [plan, ...rest] = rows(k.name);
    A.deepEqual(plan.map(Number), [k.ideal, k.build, k.taper, k.rec, k.days], k.name);
    const b = E.BASE[k.name]; if (b) A.deepEqual(rest[0], [`${E.h(b.v)} and ${b.vm} miles`, `${E.h(b.l)} and ${b.lm} miles`, String(b.min)], k.name);
    const f = E.FAR[k.name], last = rest[rest.length - 1][0];
    for (const x of f ? [E.h(f.to), f.mi && f.mi + ' miles', f.least && f.least + ' miles', f.max && E.h(f.max)].filter(Boolean) : [E.h(k.peak)]) A(last.includes(x), `${k.name}: ${x} is missing from “${last}”`);
  }
});

test('the user guide has the same numbers as the app', () => {
  const page = fs.readFileSync(path.join(ROOT, 'run-plan/index.html'), 'utf8');
  const topic = name => { const m = page.match(new RegExp(`<details class="gd"[^>]*><summary>${name}</summary>(.*?)</details>`, 's')); A(m, `the guide has no topic called “${name}”`); return m[1]; };
  const plain = html => html.replace(/<[^>]*>/g, ''), says = (name, words) => A(plain(topic(name)).includes(words), `“${name}” should say “${words}”`);
  const item = (name, start) => { const li = topic(name).split('<li>').map(x => plain(x.split('</li>')[0])).find(x => x.startsWith(start + ':')); A(li, `“${name}” has no line for ${start}`); return li; };
  const label = {'5K': '5K', '10K': '10K', '10-mile': '10 miles', 'half marathon': 'Half marathon', marathon: 'Marathon', '50K': '50K'}, mile = {'5K': 3.107, '10K': 6.214, '10-mile': 10, 'half marathon': 13.109, marathon: 26.219, '50K': 31.069};
  const ideal = (mi, pace, long) => E.clsFor({pace, long})(mi).ideal;
  for (const k of E.CLS) { // plan lengths, and longest runs
    A(item('How your plan is built', label[k.name]).startsWith(`${label[k.name]}: ${k.ideal} weeks`), k.name + ' plan length');
    const f = E.FAR[k.name], far = item('How your plan is built', label[k.name]);
    for (const x of f ? [E.h(f.to), f.mi && f.mi + ' miles', f.least && f.least + ' miles', f.max && E.h(f.max)].filter(Boolean) : [E.h(k.peak)]) A(far.includes(x), `${k.name} longest run: ${x} is missing from “${far}”`);
  }
  A.equal(ideal(10, 12, 60), 12); A.equal(ideal(10, 12, 55), 16); says('How your plan is built', '16 weeks, or 12 if your long run is already an hour');
  A.equal(ideal(13.109, 12), 14); A.equal(ideal(13.109, 12.5), 18); says('How your plan is built', '14 weeks, or 18 if your easy pace is slower than 12:00 a mile');
  A.equal(ideal(26.219, 13), 20); A.equal(ideal(26.219, 14.2), 22); says('How your plan is built', '20 weeks, or 22 if your easy pace is about 14:00 a mile or slower');
  A.equal(E.capLong(50) - 50, 5); A.equal(E.capLong(85) - 85, 5); A.equal(E.capLong(90) - 90, 10); says('How your plan is built', '5 minutes at most until it reaches 1 h 30 min, then by 10 minutes or 10%');
  for (const [name, b] of Object.entries(E.BASE)) A.equal(item('The base you need first', label[name]), `${label[name]}: ${E.h(b.v)} and ${b.vm} miles a week, with a long run of ${E.h(b.l)} and ${b.lm} miles`);
  const min = (mi, pace) => E.baseFor({pace}, mi).min;
  says('The base you need first', `at least ${min(13.109, 12)} weeks before a half marathon (${min(13.109, 12.5)} if your easy pace is slower than 12:00 a mile), ${min(26.219, 12)} before a marathon, or ${min(31.069, 12)} before a 50K`);
  // from zero: the fewest weeks for each race
  const fewest = mi => { for (let n = 8; n < 60; n++) { const g = E.generate(config(E, {vol: 0, long: 0, rw: 0, lay: E.suggest('hv', 3), races: [race(E, n, mi, mi > 10.5 ? {bq: 1} : {})]})); if (!g.thin && g.weeks[0].phase === 'start') return n; } };
  says('Start from zero', `at least ${fewest(mile['10-mile'])} weeks for 10 miles, ${fewest(mile['half marathon'])} for a half marathon`); says('Start from zero', `about ${fewest(mile.marathon)} for a marathon`);
  A.equal(fewest(mile['5K']), 12); A.equal(fewest(mile['10K']), 12); says('Start from zero', 'your 5K or 10K is less than 12 weeks away');
  says('Change your plan', `at least ${E.ASK.need} weeks away`);
  const B = E.BEHIND, NUM = E.NUM, missed = 'Missed runs and time off';
  says(missed, `less than ${B.share * 100}% of your planned time over the last ${NUM[B.wk]} weeks`); says(missed, `more than ${Math.round(B.jump * 100 - 100)}% longer than your longest run in the last ${NUM[B.wk]} weeks`);
  for (const [w, x] of Object.entries(B.off)) says(missed, `${w} weeks off: about ${x * 100}%`); says(missed, `${B.over} weeks or more`); says(missed, `miss ${NUM[B.miss]} of the three runs`);
  says('Log your runs', `logged ${NUM[E.LOGS]} runs`);
  const readmeAll = fs.readFileSync(path.join(ROOT, 'run-plan/README.md'), 'utf8');
  const readme = fs.readFileSync(path.join(ROOT, 'run-plan/README.md'), 'utf8').split('### 9.')[1].split('\n### ')[0];
  for (const x of [`at least ${NUM[E.LOGS]} runs checked off`, `about ${B.off[2] * 100}% after two weeks without a run, ${B.off[3] * 100}% after three, and ${B.off[4] * 100}% after four`, `After ${NUM[B.away]} weeks without a check-off`, `Less than ${B.share * 100}% of the planned time`, `more than ${Math.round(B.jump * 100 - 100)}% longer`, `${NUM[B.miss]} or more of last week's runs were missed or cut to less than ${E.FULL * 100}%`, `doesn't ask again for ${NUM[B.quiet]} weeks`]) A(readme.includes(x), 'README rule 9 should say ' + x);
  says('Run/walk', `After ${E.LADDER[E.LADDER.length - 1][0]}-minute stretches`);
  A(readmeAll.includes(`Past ${E.OVER * 100}%`.replace(/\.0+\d*/, ''))); A(readmeAll.includes(`up to an average of ${E.MID} min`)); A(readmeAll.includes(`${E.TAPER_SPEED[0]} min at most in the first taper week, and ${E.TAPER_SPEED[1]} in the second`));
});

test('suggested weeks', () => {
  for (const prog of ['hv', 'bw']) for (const n of [3, 4, 5]) A.deepEqual(E.checkLayout(E.suggest(prog, n), prog), {err: [], warn: []});
  A.deepEqual([3, 4, 5].map(n => E.suggest('hv', n).run), [[1, 3, 5], [0, 2, 3, 5], [1, 2, 3, 5, 6]]);
  for (const vol of [0, 119, 120, 300, 600]) A.equal(E.startDays(config(E, {vol, races: [race(E, 20, 26.219)]})), vol < 120 ? 3 : 4, 'five days is the runner’s choice');
  A.equal(E.startDays(config(E, {vol: 60, races: [race(E, 24, 31.069)]})), 4);
});

test('a planned fourth day only starts in an easy week, clear of races and run/walk', () => {
  const r = random(21);
  for (let n = 0; n < 200; n++) {
    const c = runner(E, r, {lay: E.suggest('hv', 3), prog: 'hv', lvl: 'p2'}), good = E.goodWeeks({cfg: copy(c), frozen: []}, START); if (!good.length) continue;
    const from = r.pick(good), plan = E.generate({...copy(c), next: {from, lay: E.suggest('hv', 4)}}), before = E.generate(copy(c));
    const w = before.weeks.find(x => x.start === from);
    A(!items([w]).some(i => i.t === 'race' || isRun(i) && i.rw != null)); A(w.cut || before.weeks[before.weeks.indexOf(w) - 1].phase === 'recover', 'an easy week');
    A(!c.races.some(x => x.pri === 'B' && E.monday(x.date) === E.addD(from, 7)), 'not the week before a B race');
    A.equal(JSON.stringify(plan.weeks.filter(x => x.start < from).map(x => x.days)), JSON.stringify(before.weeks.filter(x => x.start < from).map(x => x.days)));
  }
});

test('race plans use what was logged', () => {
  const key = (d, i) => d.date + '|' + i.t + (i.t === 'race' ? '|' + i.n : '');
  const made = (c, today, ran) => { // ran says what happened on each past run: true, minutes, or nothing
    const plan = {cfg: copy(c), frozen: [], done: {}, ran: {}};
    for (const d of flat(E.generate(copy(c)).weeks)) for (const i of d.it) if (d.date < today && isRun(i)) { const v = ran(d, i); if (v) plan.done[key(d, i)] = 1; if (v > 1) plan.ran[key(d, i)] = {m: v}; }
    return plan;
  };
  const of = (plan, today) => { const g = E.allWeeks(plan, today), r = plan.cfg.races[0]; return E.racePlan(plan.cfg, g.weeks, r, g.log); };
  const c = config(E, {long: 60, lay: E.suggest('hv', 3), races: [race(E, 16, 13.109)]}), sched = E.racePlan(c, E.generate(copy(c)).weeks, c.races[0]);
  const day = week => E.addD(START, 7 * (week - 1)), late = day(12);
  A.equal(sched.walk, null); A.equal(sched.less, false);

  const none = of(made(c, day(16), () => false), day(16)), all = of(made(c, day(16), () => true), day(16));
  A.deepEqual(none, sched, 'someone who never logs keeps the race plan from the schedule'); A.deepEqual(all, sched, 'every run as planned changes nothing');

  const half = of(made(c, day(16), (d, i) => i.t === 'long' && d.date >= late ? Math.round(i.m / 2) : true), day(16));
  A(half.less && half.walk && half.mode === 'breaks', 'half of each long run adds walk breaks'); A(half.m <= 70 && half.m >= 40);
  const missed = of(made(c, day(16), (d, i) => i.t !== 'long' || d.date < late), day(16));
  A(missed.less && missed.walk, 'long runs that were not checked off count as missed');
  const more = of(made(c, day(16), (d, i) => i.t === 'long' ? i.m + 20 : true), day(16));
  A.equal(more.m, sched.m + 20); A.equal(more.less, false);

  const early = of(made(c, day(6), (d, i) => i.t === 'long' ? 20 : true), day(6));
  A.equal(early.less, false, 'runs still to come count as planned'); A.equal(early.walk, null);
  const two = made(c, day(16), () => false); let n = 0;
  for (const d of flat(E.generate(copy(c)).weeks)) for (const i of d.it) if (isRun(i) && d.date > late && n < 2) { two.done[key(d, i)] = 1; two.ran[key(d, i)] = {m: 10}; n++; }
  A.deepEqual(of(two, day(16)), sched, 'two check-offs are too few to go by');
  const gone = made(c, day(16), (d, i) => d.date < day(12)); A(of(gone, day(16)).walk, 'four weeks without a run add walk breaks');
  A.deepEqual(of({...gone, adv: {ran: day(16)}}, day(16)), sched, 'unless the runner says they kept running');

  // finished weeks are stored, and give the same answer
  const plan = made(c, day(16), (d, i) => i.t === 'long' && d.date >= late ? 45 : true), stored = E.anchor(copy(plan), day(16));
  A(stored.frozen.length > 10); A.equal(of(stored, day(16)).m, of(plan, day(16)).m); A.deepEqual(of(stored, day(16)).walk, of(plan, day(16)).walk);

  // the 12-week program: going 30 minutes without a break has to have happened
  const z = config(E, {vol: 0, long: 0, rw: 0, lay: E.suggest('hv', 3), races: [race(E, 14, 3.107)]}), eve = E.addD(z.races[0].date, -1);
  const ok = of(made(z, eve, () => true), eve), short = of(made(z, eve, (d, i) => i.iv ? 10 : i.t === 'long' ? 10 : 10), eve);
  A.equal(ok.walk, null); A(short.walk, 'a runner who only did 10 minutes at a time gets walk breaks');

  // logging never changes the training
  const train = p => JSON.stringify(flat(E.allWeeks(p, day(12)).weeks).map(d => d.it.map(i => [i.t, i.m, i.rw])));
  A.equal(train(made(c, day(12), (d, i) => i.t === 'long' ? 20 : i.t === 'run')), train({cfg: copy(c), frozen: [], done: {}}));
});

test('a saved plan keeps what was logged, and drops anything that is not a run', () => {
  const c = config(E, {races: [race(E, 16, 13.109)]}), k = '2027-01-09|long';
  const p = E.clean({v: 1, cfg: c, frozen: [], done: {[k]: 1}, ran: {[k]: {m: 72, mi: 6, x: 1}, '2027-01-05|run': {m: 30}, bad: {m: 'x'}}});
  A.deepEqual(p.ran, {[k]: {m: 72, mi: 6}}); A.equal(E.clean({v: 1, cfg: c, frozen: [], done: {}}).ran, undefined);
});

// A plan at the start of week `at`, with what happened on each run before it: true, minutes, or nothing
function ranTo(c, at, ran) {
  const plan = {cfg: copy(c), frozen: [], done: {}, ran: {}}, today = E.addD(c.start, 7 * (at - 1));
  E.generate(copy(c)).weeks.slice(0, at - 1).forEach((w, n) => w.days.forEach(d => d.it.forEach(i => {
    if (!isRun(i) && i.t !== 'race') return;
    const v = ran(n + 1, i), k = d.date + '|' + i.t + (i.t === 'race' ? '|' + i.n : ''); if (v) plan.done[k] = 1; if (v > 1) plan.ran[k] = {m: v};
  })));
  return {plan, today};
}
const longs = (p, from) => E.allWeeks(p).weeks.filter(w => w.start >= from).map(w => (items([w]).find(i => i.t === 'long') || {m: 0}).m);

test('falling behind offers a plan built from what was run', () => {
  const c = config(E, {lay: E.suggest('hv', 3), races: [race(E, 16, 13.109, {bq: 1})]});
  const at9 = ran => { const {plan, today} = ranTo(c, 9, ran), saved = JSON.stringify(plan), b = E.behind(plan, today); A.equal(JSON.stringify(plan), saved, 'asking changes nothing'); return b && {...b, longs: longs(b.plan, today)}; };
  A.equal(at9(() => true), null, 'everything as planned'); A.equal(at9(() => false), null, 'someone who never logs');
  A.equal(at9((w, i) => i.m + 15), null, 'more than planned');
  A.equal(at9((w, i) => w === 8 && i.t === 'long' ? 30 : true), null, 'one short long run'); A.equal(at9((w, i) => !(w === 8 && i.t === 'long')), null, 'one missed long run');

  const half = at9((w, i) => i.t === 'long' && w > 5 ? ({6: 45, 7: 40, 8: 45})[w] : Math.min(i.m, 45));
  A(half.jump); A.deepEqual(half.longs.slice(0, 6), [50, 55, 40, 60, 65, 70]);
  const off = at9(w => w < 7); A.equal(off.away, 2); A.deepEqual(off.longs.slice(0, 6), [60, 65, 45, 70, 75, 80]);
  const one = at9(w => w < 8); A(!one.jump && one.few); A.deepEqual(one.longs.slice(0, 6), [85, 90, 65, 100, 110, 120]);
  A(E.allWeeks(half.plan).warn.some(x => /only time to build your long run/.test(x)));

  const {plan, today} = ranTo(c, 9, w => w < 7);
  A.equal(E.behind({...plan, adv: {noBack: E.addD(today, 21)}}, today), null, 'quiet after an answer');
  const done = copy(plan), w = E.allWeeks(plan).weeks[8], d = w.days.find(x => x.it.some(i => i.t === 'long')); done.done[d.date + '|long'] = 1; A.equal(E.behind(done, d.date), null, 'not after this week’s long run');
  const {plan: late, today: t2} = ranTo(c, 15, w => w < 13); A.equal(E.behind(late, t2), null, 'two weeks off in the taper');
  A.equal(JSON.stringify(E.allWeeks(off.plan).weeks.slice(0, 8)), JSON.stringify(E.generate(copy(c)).weeks.slice(0, 8)), 'finished weeks stay as they were');
});

test('the 12-week program repeats weeks instead', () => {
  const c = config(E, {vol: 0, long: 0, rw: 0, lay: E.suggest('hv', 3), races: [race(E, 17, 6.55)]}), all = longs({cfg: copy(c), frozen: []}, START);
  const at = (n, ran, x = c) => { const {plan, today} = ranTo(x, n, ran), b = E.behind(plan, today); return b && {...b, longs: longs(b.plan, today)}; };
  A.equal(at(8, () => true), null); A.equal(at(8, (w, i) => !(w === 7 && i.t === 'long')), null, 'one missed run');
  const one = at(8, (w, i) => !(w === 7 && i.t !== 'long')); A.equal(one.k, 'repeat'); A.deepEqual(one.longs.slice(0, 6), all.slice(6, 12), 'last week again');
  A(at(8, (w, i) => w === 7 ? 10 : true), 'runs cut short count too');
  const two = at(9, w => w < 7); A.equal(two.away, 2); A.deepEqual(two.longs.slice(0, 7), all.slice(5, 12), 'back to the last finished week');
  const end = at(13, w => w < 12); A.deepEqual(end.longs.slice(0, 2), [60, 65], 'the last week of the program');
  const goal = config(E, {vol: 0, long: 0, rw: 0, lay: E.suggest('hv', 3), races: [race(E, 12, 3.107, {nr: 1})]});
  A.equal(at(8, w => w < 7, goal).plan.cfg.races[0].date, E.addD(goal.races[0].date, 7)); A.equal(at(9, w => w < 7, goal).plan.cfg.races[0].date, E.addD(goal.races[0].date, 21));
});

test('random runners: an adjustment is always easier, and never a big jump', () => {
  const r = random(9); let n = 0;
  for (let j = 0; j < 1500; j++) {
    const c = runner(E, r), weeks = E.generate(copy(c)).weeks, at = 2 + r.int(weeks.length - 2), how = r.pick([() => true, (w, i) => i.t === 'long' && w > at - 4 ? Math.round(i.m / 2) : true, w => w < at - 2, () => r.pick([true, true, false, 25])]);
    const {plan, today} = ranTo(c, at, how), b = E.behind(plan, today);
    if (!b || !b.plan) continue; n++; A(!E.generate(copy(b.plan.cfg)).thin);
    if (b.k !== 'back') continue;
    const was = longs(plan, today).slice(0, 4), now = longs(b.plan, today).slice(0, 4), sum = l => l.reduce((x, y) => x + y, 0);
    A(sum(now) <= sum(was) + 5, `${was} to ${now}`); if (b.away < 2 && b.best) A(now[0] <= Math.max(20, longest30(b.best)), `${b.best} to ${now[0]}`);
    A(E.clean({v: 1, ...copy(b.plan)}), 'can be saved');
  }
  A(n > 300);
});

test('a run cut well short does not count toward a fourth day', () => {
  const c = config(E, {lay: E.suggest('hv', 3), races: [race(E, 24, 13.109, {bq: 1})]}), k = m => { const {plan, today} = ranTo(c, 9, (w, i) => Math.round(i.m * m)); return E.kept(plan, today); };
  A(k(.85).ok); A.equal(k(.5).did, 0); A(k(.5).logs);
  const {plan, today} = ranTo(c, 9, () => false); A.equal(E.kept(plan, today).logs, false, 'someone who does not log');
});

test('long breaks', () => {
  const c = config(E, {lay: E.suggest('hv', 3), races: [race(E, 16, 13.109, {bq: 1})]}), off = (at, n, x = c) => { const {plan, today} = ranTo(x, at, w => w < at - n); return {plan, today, b: E.behind(plan, today)}; };
  const first = [2, 3, 4].map(n => { const {b, today} = off(12, n); A.equal(b.away, n); return longs(b.plan, today)[0]; }); A(first[0] > first[1] && first[1] > first[2], first.join());
  A.deepEqual([off(12, 5).b.k, off(12, 6).b.k, off(12, 5).b.plan], ['over', 'over', undefined]);
  A.equal(off(16, 3).b.k, 'ask', 'race week'); A.equal(off(16, 2).b, null);
  for (const [at, n] of [[12, 4], [12, 6], [16, 4]]) { // still running, without logging
    const {plan, today} = off(at, n); plan.adv = {ran: today}; A.equal(E.behind(plan, today), null); const later = E.addD(today, 7); A.equal(E.behind(plan, later), null, 'and it does not ask again');
    A.equal(E.clean({v: 1, ...copy(plan)}).adv.ran, today);
  }
  const z = config(E, {vol: 0, long: 0, rw: 0, lay: E.suggest('hv', 3), races: [race(E, 17, 6.55)]}), all = longs({cfg: copy(z), frozen: []}, START);
  for (const n of [2, 3, 4]) { const {b, today} = off(10, n, z); A.equal(longs(b.plan, today)[0], all[9 - n - (n - 1)], n + ' weeks off in the program'); }
  A.equal(off(10, 5, z).b.k, 'over');
});

test('the long run is about half of the week, or the plan says so', () => {
  const r = random(31); let said = 0;
  for (let j = 0; j < 600; j++) {
    const g = E.generate(runner(E, r)), most = Math.max(0, ...g.weeks.filter((w, n) => ['prep', 'base', 'build'].includes(w.phase) && !w.cut && w.run && !items([w, ...(n ? [g.weeks[n - 1]] : [])]).some(i => i.t === 'race')).map(w => w.long / w.run)), warned = g.warn.some(x => /of your week’s running/.test(x));
    if (most > .551) { A(warned, String(most)); said++; } else A(!warned || most > .549, `no warning at ${most}`);
  }
  A(said > 5);
  const half = E.generate(config(E, {lay: E.suggest('hv', 3), races: [race(E, 16, 13.109, {bq: 1})]})).weeks[13]; A.deepEqual([half.long, half.run], [120, 240]);
});

test('never more than three weeks without an easy week, and a rebuild keeps them where they are', () => {
  const r = random(44);
  for (let j = 0; j < 400; j++) {
    const c = runner(E, r, r.chance(.3) ? {cut: 3} : {}), most = c.cut ? 2 : 3, weeks = E.generate(copy(c)).weeks, plain = w => ['prep', 'base', 'build'].includes(w.phase); let run = 0;
    for (const [i, w] of weeks.entries()) { run = plain(w) && !w.cut ? run + 1 : 0; A(run <= most || run === 3 && (i === 2 || ['recover', 'start'].includes(weeks[i - 3].phase)), weeks.map(x => x.phase[0] + (x.cut ? '*' : '')).join(' ') + ' ' + JSON.stringify(c.races)); }
    if (j % 8) continue;
    for (let i = 1; i < weeks.length; i += 2) { // reopened on a later Monday
      const p = E.anchor({cfg: copy(c), frozen: [], done: {}}, weeks[i].start);
      A.deepEqual(E.allWeeks(p).weeks.map(w => w.start + !!w.cut), weeks.map(w => w.start + !!w.cut), 'rebuilt in week ' + (i + 1));
    }
  }
});

test('a planned fourth day that is no longer in a good week moves to the closest one', () => {
  const on = (name, date, mi, pri) => ({name, date, mi, pri, ...(pri === 'A' ? {bq: 1} : {})});
  const make = from => ({cfg: config(E, {start: '2026-12-28', vol: 0, long: 0, rw: 0, lay: E.suggest('hv', 3), next: {from, lay: E.suggest('hv', 4)}, races: [on('Quarter', '2027-04-24', 6.55, 'B'), on('Fall', '2027-11-13', 13.109, 'A')]}), frozen: [], done: {}});
  const good = E.goodWeeks(make('2027-05-10'), '2027-01-04'), day = E.addD(good[1], -7), p = make(day); A(!good.includes(day));
  const best = [...good].sort((a, b) => Math.abs(E.diff(a, day)) - Math.abs(E.diff(b, day)) || (a < b ? -1 : 1))[0];
  A(E.recheck(p, '2026-12-30')); A.equal(p.cfg.next.from, best); A.deepEqual(p.nm, {was: day, to: best}); A(!E.recheck(p, '2026-12-30'), 'only once');
  const ok = make(good[1]); A(!E.recheck(ok, '2026-12-30')); A.equal(ok.cfg.next.from, good[1], 'a good week stays'); A.equal(ok.nm, undefined);
  A.equal(E.nearWeek(['2027-05-10', '2027-05-24'], '2027-05-17'), '2027-05-10', 'the earlier of two');
  const none = make(day); none.cfg.races = [on('Soon', '2027-03-27', 6.214, 'A')]; A(E.recheck(none, '2026-12-30')); A.equal(none.cfg.next, undefined); A.equal(none.nm.to, null);
});

test('a plan is the same when it is reopened later', () => {
  const r = random(31), plan = g => g.weeks.map(w => [w.start, !!w.cut, w.days.map(d => d.it.filter(i => isRun(i) || i.t === 'race').map(i => i.t + i.m))]);
  for (let j = 0; j < 400; j++) {
    const c = runner(E, r), weeks = E.generate(copy(c)).weeks, day = weeks[1 + r.int(weeks.length - 1)].start;
    A.deepEqual(plan(E.allWeeks(E.anchor({cfg: copy(c), frozen: [], done: {}}, day))), plan({weeks}), 'reopened ' + day + ' ' + JSON.stringify(c.races));
  }
});

test('a race in the last week before the goal takes the long run the day before', () => {
  for (const pri of ['B', 'C']) for (const mi of [5, 13.109]) {
    const c = config(E, {races: [race(E, 14, 13.109), {name: 'Sunday race', date: E.addD(START, 7 * 12 + 6), mi, pri}]}), days = flat(E.generate(c).weeks), i = days.findIndex(d => d.it.some(x => x.n === 'Sunday race'));
    A(i > 0 && !days[i - 1].it.some(x => x.t === 'long'), pri + mi + ': no long run on Saturday'); A(!days[i].it.some(isRun), 'no other run that day');
  }
});

test('an easy week moves off a long C race when there is room', () => {
  const at = o => E.generate(config(E, {races: [race(E, 20, 13.109), ...o]})).weeks.map(w => !!w.cut), plain = at([]), w = plain.indexOf(true, 4); // an easy week in the middle of the plan
  A(w > 0); A(!at([race(E, w + 1, 10, {name: 'C', pri: 'C'})])[w], 'not in the race week');
});

test('an easy week every third week, for someone who picks it', () => {
  const r = random(17);
  for (let j = 0; j < 300; j++) {
    const c = runner(E, r, {cut: 3}), W = E.generate(c).weeks; let run = 0;
    for (const w of W) { if (w.phase === 'start' || w.phase === 'taper' || w.phase === 'recover' || w.cut || items([w]).some(i => i.t === 'race')) run = 0; else run++; if (!c.races.some(x => x.pri === 'B') && c.vol) A(run <= 4, W.map(x => x.phase[0] + (x.cut ? '*' : '')).join(' ')); }
  }
  const cuts = cut => E.generate(config(E, {...(cut ? {cut} : {}), races: [race(E, 20, 26.219, {bq: 1})], vol: 200, long: 90})).weeks.map((w, i) => w.cut && i + 1).filter(Boolean);
  A.deepEqual(cuts(), [4, 8, 12, 16]); A.deepEqual(cuts(3), [4, 7, 10, 13, 16]);
  const c = config(E, {races: [race(E, 16, 13.109)]}); A.equal(E.clean({v: 1, cfg: {...copy(c), cut: 3}, frozen: [], done: {}}).cfg.cut, 3); A.equal(E.clean({v: 1, cfg: {...copy(c), cut: 9}, frozen: [], done: {}}).cfg.cut, undefined);
});

test('speed workouts get shorter in the taper', () => {
  const r = random(8);
  for (let j = 0; j < 400; j++) { const W = E.generate(runner(E, r, {lay: E.suggest('hv', 4), prog: 'hv', lvl: 'p2'})).weeks; let n = 0; for (const w of W) { if (w.phase !== 'taper') { n = 0; continue; } const s = items([w]).find(i => i.t === 'speed'); if (s) A(s.m <= E.TAPER_SPEED[Math.min(n, 1)], s.m + ' in taper week ' + (n + 1)); n++; } }
});

test('a tune-up race before the goal race does not hide the longest run', () => {
  for (const pace of [7, 8, 9, 10, 11]) for (const before of [3, 4, 5]) {
    const c = config(E, {lay: E.suggest('hv', 4), vol: pace < 9 ? 330 : 220, long: pace < 9 ? 100 : 90, pace, races: [race(E, 20, 26.219, {bq: 1}), race(E, 20 - before, 13.109, {pri: 'B', name: 'Tune-up'})]}), plan = {cfg: copy(c), frozen: [], done: {}}, today = E.addD(START, 7 * 18);
    A.equal(E.racePlan(c, E.generate(copy(c)).weeks, c.races[0]).walk, null, `${pace}:00, ${before} weeks before`);
    const stored = E.anchor(copy(plan), today), g = E.allWeeks(stored, today); A.equal(E.racePlan(stored.cfg, g.weeks, c.races[0], g.log).walk, null, 'after finished weeks are stored'); A(!/walk/i.test(items(g.weeks).find(i => i.t === 'race' && i.pri === 'A').d));
  }
  const c = config(E, {lay: E.suggest('hv', 4), vol: 220, long: 90, pace: 10, races: [race(E, 20, 26.219, {bq: 1})]}), {plan, today} = ranTo(c, 20, w => w < 17), g = E.allWeeks(plan, today), q = E.racePlan(c, g.weeks, c.races[0], g.log);
  A(q.less && !q.far, 'missed training since then: only the last 30 days count');
});

test('still sick after adjusting: it asks again the next week, and only then', () => {
  const c = config(E, {lay: E.suggest('hv', 4), vol: 175, long: 65, races: [race(E, 17, 13.109, {bq: 1})]}), {plan, today} = ranTo(c, 10, w => w < 9), at = n => E.addD(START, 7 * (n - 1)), p = E.behind(plan, today).plan;
  p.adv = {backAt: today, noBack: at(13)}; A.equal(E.behind(p, E.addD(today, 3)), null, 'not the same week'); const b = E.behind(p, at(11)); A.equal(b.away, 2); A.equal(E.advise(p, at(11)), null, 'and no suggestion to run fewer days');
  for (const w of E.allWeeks(p).weeks) for (const d of w.days) if (d.date >= today && d.date < at(11)) for (const i of d.it) if (isRun(i)) p.done[d.date + '|' + i.t] = 1; A.equal(E.behind(p, at(11)), null, 'back to running: quiet');
});
