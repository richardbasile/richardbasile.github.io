// Shows which plans a change to the training rules would alter, against an earlier commit.
// node tests/run-plan-compare.js            compares with the last commit
// node tests/run-plan-compare.js abc123 500 compares with abc123, using 500 plans
const {load, random, copy, runner, race} = require('./engine.js');
const rev = process.argv[2] || 'HEAD', count = +process.argv[3] || 1500, now = load(), was = load(rev), r = random(17);
let changed = 0, words = 0, shown = 0;
for (let n = 0; n < count; n++) {
  const c = runner(now, r, r.chance(.1) ? {vol: 240, long: 90, races: [race(now, r.pick([24, 30]), 31.069)]} : {});
  let a, b; try { a = now.generate(copy(c)); b = was.generate(copy(c)); } catch (e) { console.log('error', e.message, JSON.stringify(c)); process.exitCode = 1; continue; }
  const key = g => JSON.stringify(g.weeks.map(w => w.days.map(d => d.it.map(i => [i.t, i.m, i.rw]))));
  if (key(a) !== key(b)) {
    changed++;
    if (shown++ < 3) {
      const i = a.weeks.findIndex((w, j) => key({weeks: [w]}) !== key({weeks: [b.weeks[j]]})), line = w => w && w.days.map(d => d.it.filter(x => x.m).map(x => x.t[0] + x.m).join('+') || '-').join(' ');
      console.log(`\n${c.races[0].mi} mi, ${c.lay.run.length} days, ${c.vol} min a week, pace ${c.pace}. Week ${i + 1}:\n  was ${line(b.weeks[i])}\n  now ${line(a.weeks[i])}`);
    }
  } else if (JSON.stringify([a.weeks.map(w => w.days), a.warn]) !== JSON.stringify([b.weeks.map(w => w.days), b.warn])) words++;
}
console.log(`\n${count} plans against ${rev}: ${changed} with different training, ${words} with only different wording.`);
