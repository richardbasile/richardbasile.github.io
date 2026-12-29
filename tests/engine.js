// Loads Run Plan's training rules out of run-plan/index.html, without the page.
// load() reads the working copy. load('abc123') reads an earlier commit, to compare against.
const fs = require('fs'), path = require('path'), {execFileSync} = require('child_process');
const ROOT = path.join(__dirname, '..');

function load(rev) {
  const html = rev
    ? execFileSync('git', ['show', `${rev}:run-plan/index.html`], {cwd: ROOT, encoding: 'utf8', maxBuffer: 1e8})
    : fs.readFileSync(path.join(ROOT, 'run-plan/index.html'), 'utf8');
  const from = html.indexOf('const Engine=');
  const E = new Function(html.slice(from, html.indexOf('</script>', from)) + ';return Engine')();
  // clean() checks a saved plan. It lives in the page's script, so cut it out the same way.
  const a = html.indexOf('const isD=s=>'), b = html.indexOf("/* a saved plan that can't");
  E.clean = new Function('E', html.slice(a, b) + ';return clean')(E);
  return E;
}

// The same "random" numbers every run, so a failure can be repeated.
function random(seed) {
  const next = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  return {next, pick: list => list[Math.floor(next() * list.length)], int: n => Math.floor(next() * n), chance: p => next() < p};
}

const START = '2027-01-04'; // a Monday
const copy = o => JSON.parse(JSON.stringify(o));
const config = (E, o = {}) => ({start: START, vol: 150, long: 60, rw: null, rwk: false, rs: 2, unit: 'min', pace: 12, prog: 'hv', lvl: 'p2',
  lay: E.suggest('hv', 4), sw: {}, hold: {}, races: [], ...o});
const race = (E, week, mi, o = {}) => ({name: 'Goal', date: E.addD(START, 7 * (week - 1) + 5), mi, pri: 'A', ...o}); // Saturday of that week

// A random runner with a goal race and a few races along the way.
function runner(E, r, o = {}) {
  const days = r.pick([3, 3, 4, 4, 5]), weeks = r.pick([8, 12, 16, 20, 28, 40]), zero = r.chance(.3), vol = zero ? 0 : r.pick([60, 90, 150, 240, 300]);
  const prog = r.pick(['hv', 'bw']), races = [race(E, weeks, r.pick([3.107, 6.214, 10, 13.109, 26.219]))];
  for (let i = 0; i < r.int(4); i++) {
    const date = E.addD(START, 7 * r.int(weeks - 1) + r.pick([5, 6]));
    if (!races.some(x => x.date === date)) races.push({name: 'Race ' + i, date, mi: r.pick([3.107, 5, 6.214, 10]), pri: r.pick(['B', 'C', 'C'])});
  }
  return config(E, {vol, long: Math.round(vol * .4), rw: zero ? 0 : r.pick([null, null, 3]), pace: r.pick([8, 10, 12, 15]), prog,
    lvl: r.pick(prog === 'hv' ? ['p1', 'p2', 'p3'] : ['t1', 't2', 't3']), lay: E.suggest(prog, days), races, ...o});
}

module.exports = {ROOT, START, load, random, copy, config, race, runner};
