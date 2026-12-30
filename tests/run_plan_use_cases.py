"""Made-up runners who use Run Plan the way real people might. Run with: python3 tests/run_plan_use_cases.py"""
import datetime, re
from browser import run
from run_plan_app import APP, DAY1, add_goal, add_race, error, go, next_step, pick_date, running, saved, text

monday = lambda n: (datetime.date.fromisoformat(DAY1) + datetime.timedelta(7 * (n - 1))).isoformat()  # the Monday of week n
card = lambda g: g.inner_text('#bh') if g.locator('#bh').count() else ''
READ = "JSON.parse(localStorage['trainplan.v1'])"


def known(name, ok):
    """a problem that isn't fixed yet"""
    print('  KNOWN ' + name if not ok else '  FIXED ' + name + ' (change known to s.check)')


def setup(s, races=(), goal=None, vol=0, long='', pace='12:00', unit=None, by=None, rw=None, days=None, cut=None, build=True, **phone):
    c = s.phone(**phone); g = s.open(c, APP, DAY1)
    if goal: add_goal(g, goal)
    for r in races: add_race(g, *r)
    next_step(g)
    if unit: g.click(f'[data-a=unit][data-v={unit}]')
    running(g, vol, long, pace)
    if rw is not None: g.select_option('#rw', str(rw))
    if by: g.click(f'[data-a=by][data-v={by}]')
    next_step(g)
    if days: g.click(f'[data-a=preset][data-v="{days}"]')
    if cut: g.click(f'[data-a=cut][data-v="{cut}"]')
    if build: next_step(g); next_step(g); g.wait_for_selector('.wn')
    return c, g


def ran(g, week, how='true'):
    """log one week. how is a test of each run (x), such as x.t==='long', or minutes"""
    g.evaluate("""([a,b,how])=>{const f=new Function('x','return '+how),p=%s;p.ran=p.ran||{};for(const d of Engine.allWeeks(p).weeks.flatMap(w=>w.days))if(d.date>=a&&d.date<b)for(const i of d.it)if(Engine.RUNS.includes(i.t)||i.t==='race'){
      const v=f(i),k=d.date+'|'+i.t+(i.t==='race'?'|'+i.n:'');if(v){p.done[k]=1;if(v>1)p.ran[k]={m:v}}}localStorage['trainplan.v1']=JSON.stringify(p)}""" % READ, [monday(week), monday(week + 1), how])


def weeks(g):
    return g.evaluate("()=>Engine.allWeeks(%s).weeks.map(w=>({start:w.start,phase:w.phase,cut:w.cut,long:w.long,run:w.run}))" % READ)


def season(s, c, first, last, how=lambda n: 'true', answer=None):
    """open the app every Monday, after logging the week before. Returns the cards that came up, by week"""
    seen = {}
    for n in range(first, last + 1):
        if n > first: g = s.open(c, APP, monday(n)); ran(g, n - 1, how(n - 1)); g.close()
        g = s.open(c, APP, monday(n)); t = ' '.join(x.inner_text() for x in g.locator('.note').all() if 'Install' not in x.inner_text())
        if t: seen[n] = t
        if answer and card(g): g.click(f'#bh [data-v={answer}]')
        if re.search('undefined|NaN|\\[object', text(g)): seen[n] = 'BROKEN ' + t
        g.close()
    return seen


def maria(s):
    """Maria, new to running, no race. She wants to finish a 5K, and logs every run"""
    c, g = setup(s, goal='3.107', pace='14:00'); w = weeks(g)
    s.check('gets the 12-week program and a goal day', [x['phase'] for x in w[:12]] == ['start'] * 12 and w[12]['phase'] == 'recover')
    seen = season(s, c, 1, 13); s.check('isn’t interrupted along the way', list(seen) == [13], seen); s.check('is told she did it', 'You did it' in seen[13])
    g = s.open(c, APP, monday(13)); go(g, 'races'); s.check('can pick what’s next', 'Train for a distance' in text(g))


def dan(s):
    """Dan, 57, from zero. A 10K in April and a half in November. He misses most of two weeks of the program"""
    c, g = setup(s, [('Spring 10K', '2027-04-24', '6.214', 'B'), ('Fall Half', '2027-11-13', '13.109')])
    seen = season(s, c, 1, 13, lambda n: "x.t==='long'" if n in (7, 8) else 'true', 'go'); g = s.open(c, APP, monday(13)); w = weeks(g)
    s.check('is asked to repeat each time, and only then', [n for n in seen if 'Repeat last week' in seen[n]] == [8, 9] and len(seen) == 2, seen)
    s.check('finishes the program two weeks later, before his race', [x['phase'] for x in w].count('start') == 14 and w[13]['start'] < '2027-04-24')
    go(g, 'raceplans'); s.check('is ready for the 10K', 'run 2 min' not in text(g))


def linda(s):
    """Linda, 66, runs 2 minutes and walks 1. A half at 15:00 a mile, with an easy week every third week"""
    c, g = setup(s, [('City Half', '2027-06-12', '13.109')], vol=120, long=45, pace='15:00', rw=2, cut=3); w = weeks(g); run = most = 0
    for x in w:
        run = 0 if x['cut'] or x['phase'] in ('taper', 'recover') else run + 1; most = max(most, run if x['phase'] != 'prep' else 0)
    s.check('never goes more than two hard weeks in a row', most <= 2, most); s.check('reaches 10 miles', max(x['long'] for x in w) == 150)
    go(g, 'raceplans'); s.check('races the way she trains', 'run 2 min, walk 1 min' in text(g))


def kevin(s):
    """Kevin wants too much too soon"""
    c, g = setup(s, [('Spring Marathon', '2027-03-20', '26.219')], vol=60, long=25, pace='10:00', build=False)
    s.check('a marathon in 12 weeks: stopped, with the earliest week that works', 'isn’t enough time' in error(g) and '2027' in error(g), error(g))
    c, g = setup(s, [('Winter 10K', '2027-01-30', '6.214')], build=False); next_step(g)
    s.check('a 10K in 5 weeks from zero: allowed, with plain warnings', 'consider a later race' in text(g) and 'You have 5 weeks' in text(g))


def tom(s):
    """Tom, 7:30 a mile and 6 hours a week. A marathon, with a tune-up half four weeks before"""
    c, g = setup(s, [('Big Marathon', '2027-05-22', '26.219')], vol=360, long=110, pace='7:30', days=5); w = weeks(g)
    s.check('keeps his volume in week 1', w[0]['run'] == 360); go(g, 'raceplans'); s.check('marathon alone: no walk breaks', 'walk 1 min' not in text(g))
    c, g = setup(s, [('Big Marathon', '2027-05-22', '26.219'), ('Tune-up Half', '2027-04-24', '13.109', 'B')], vol=360, long=110, pace='7:30', days=5); go(g, 'raceplans')
    s.check('with the tune-up half, his marathon plan still has no walk breaks', 'walk 1 min' not in text(g))


def priya(s):
    """Priya trains for a half in miles on four days, and logs. She has the flu in weeks 9 and 10"""
    c, g = setup(s, [('Spring Half', '2027-04-24', '13.109')], vol=16, long=6, pace='11:00', unit='mi', by='mi', days=4)
    s.check('sees miles', 'Easy run\n3 mi' in text(g).replace('\n\n', '\n')); before = [x['long'] for x in weeks(g)]
    seen = season(s, c, 1, 11, lambda n: 'false' if n in (9, 10) else 'true', 'go'); g = s.open(c, APP, monday(11)); now = weeks(g)[10]['long']
    s.check('is asked after the first week off', list(seen)[0] == 10 and 'Adjust your plan' in seen[10], seen)
    s.check('still sick the next week: is offered a bigger step back', 'two weeks' in seen.get(11, '') and now <= .8 * before[6], (now, seen))
    s.check('the flu doesn’t lead to “Would 3 running days fit better?”', '3 running days fit better' not in seen.get(11, ''))
    seen = season(s, c, 11, 13, answer='go'); s.check('isn’t asked again over a small change once she’s back', 13 not in seen)


def jess(s):
    """Jess never logs"""
    c, g = setup(s, [('Fall Half', '2027-07-10', '13.109')], vol=150, long=60, days=3)
    g = s.open(c, APP, monday(6)); n = weeks(g); g.click('[data-a=hold]'); s.check('repeats a rough week by herself', weeks(g)[7]['long'] <= n[7]['long'] and g.locator('text=Undo the repeat').count() == 1); g.close()
    s.check('is never told she missed runs', list(season(s, c, 6, 28, lambda n: 'false')) == [])
    g = s.open(c, APP, monday(28)); go(g, 'raceplans'); s.check('her race plan uses the schedule', 'Your longest run or race in the month before is 2 h' in text(g) and 'logged so far' not in text(g))


def marcus(s):
    """Marcus logs, gets hurt after week 8, and comes back in week 14"""
    c, g = setup(s, [('Summer 10K', '2027-07-10', '6.214')], vol=120, long=45, days=3)
    for n in range(1, 9): ran(g, n)
    g = s.open(c, APP, monday(14)); s.check('is asked if he was away', 'Have you been away?' in card(g) and 'five weeks' in card(g)); g.click('#bh a[href="#start"]'); g.wait_for_timeout(200)
    g.fill('#vol', '60'); g.fill('#lng', '20'); g.click('[data-b=save]'); g.wait_for_timeout(300); w = weeks(g)
    s.check('starts again from what he can do now', w[13]['long'] == 20 and w[13]['run'] <= 65 and card(g) == ''); s.check('and never jumps', all(b['long'] - a['long'] <= 20 for a, b in zip(w[13:], w[14:]) if b['phase'] in ('base', 'build')))


def amy(s):
    """Amy's 10K moves back four weeks, and then she adds a fall marathon"""
    c, g = setup(s, [('City 10K', '2027-04-10', '6.214')], vol=120, long=45, days=3); old = weeks(g)[:5]; g = s.open(c, APP, monday(6)); go(g, 'races'); g.click('[data-a=raceEdit]')
    pick_date(g, 'rd', '2027-05-08'); g.click('[data-a=raceSave]'); g.click('[data-b=save]'); g.wait_for_timeout(300); s.check('finished weeks stay as they were', weeks(g)[:5] == old and saved(g)['cfg']['races'][0]['date'] == '2027-05-08')
    go(g, 'races'); add_race(g, 'Fall Marathon', '2027-10-16', '26.219'); g.click('[data-b=save]'); g.wait_for_timeout(300); w = weeks(g); gap = [x for x in w if '2027-05-10' <= x['start']]
    s.check('the marathon gets base weeks after the 10K', error(g) == '' and any(x['phase'] == 'prep' for x in gap), error(g)); go(g, 'plan'); s.check('is told three days is few for it', 'four running days for a marathon' in text(g))


def rosa(s):
    """Rosa starts from zero and can only do long runs on Sunday"""
    c, g = setup(s, goal='3.107', build=False); g.click('[data-k=long][data-d="6"]'); next_step(g)
    s.check('can move her long run to Sunday in one tap', error(g) == '')
    if error(g):
        g.click('[data-k=run][data-d="5"]'); next_step(g); s.check('it works after she also turns off Saturday', error(g) == '', error(g))


def omar(s):
    """Omar, a nurse, does his long run on Wednesday. His race is on a Sunday"""
    c, g = setup(s, [('Sunday 10K', '2027-04-11', '6.214')], vol=100, long=40, days=3, build=False)
    for q in ('long][data-d="2"]', 'run][data-d="1"]', 'run][data-d="3"]', 'run][data-d="4"]', 'run][data-d="6"]'): g.click('[data-k=' + q)
    next_step(g); next_step(g); g.wait_for_selector('.wn')
    s.check('runs Wednesday, Friday, and Sunday', saved(g)['cfg']['lay']['run'] == [2, 4, 6]); g = s.open(c, APP, '2027-04-05'); t = text(g)
    s.check('rests the day before the race', 'Rest day.' in t[t.index('Saturday, Apr 10'):t.index('Sunday, Apr 11')] and 'Sunday 10K' in t[t.index('Sunday, Apr 11'):])


def nina(s):
    """Nina runs a 5K for fun almost every other weekend before her half"""
    days = ['2027-01-16', '2027-01-30', '2027-02-13', '2027-02-27', '2027-03-13', '2027-03-27', '2027-04-10', '2027-04-24']
    c, g = setup(s, [('Big Half', '2027-05-15', '13.109')] + [(f'Fun 5K {n}', d, '3.107', 'C') for n, d in enumerate(days)], vol=150, long=60, days=4)
    s.check('still builds to 2 hours', max(x['long'] for x in weeks(g)) >= 120); go(g, 'raceplans'); s.check('gets a race plan for all nine', text(g).count('Fun 5K') >= 8 and 'Big Half' in text(g))


def ben(s):
    """Ben makes mistakes typing"""
    g = s.open(s.phone(320), APP, DAY1); add_race(g, 'Summer Half', '2027-06-12', '13.109'); next_step(g); s.check('nothing typed yet: no questions', g.locator('#um:visible, #km:visible').count() == 0)
    running(g, 15, 6, '10:00'); s.check('15 and 6 as minutes: is asked if he meant miles', 'Did you mean miles?' in text(g) and s.fits(g)); g.click('[data-a=unit][data-v=mi]'); g.fill('#vol', '15'); g.fill('#lng', '6'); s.check('and not after he fixes it', g.locator('#um:visible').count() == 0)
    g.click('[data-a=unit][data-v=min]'); running(g, 120, 40, '5:30'); s.check('5:30 a mile as an easy pace: is asked if he meant kilometers', 'pace per kilometer, enter 8:51' in text(g)); g.fill('#pace', '8:51'); s.check('and not after he fixes it', g.locator('#km:visible').count() == 0)
    c, g = setup(s, [('Summer 10K', '2027-06-12', '6.214')], vol=120, long=40, days=3); g.locator('.chk').last.click(); s.check('a run checked off by accident', len(saved(g)['done']) == 1); g.locator('.chk').last.click(); s.check('can be unchecked', saved(g)['done'] == {})


def lee(s):
    """Lee logs every run, but skips the race"""
    c, g = setup(s, [('Spring 10K', '2027-03-06', '6.214')], vol=120, long=50, days=3)
    for n in range(1, 10): ran(g, n)
    g = s.open(c, APP, '2027-03-08'); s.check('is asked what’s next', 'What’s next?' in text(g)); s.check('isn’t told “Well done” for a race that wasn’t checked off', 'Well done' not in text(g))


def paul(s):
    """Paul moves to a new phone halfway through"""
    c, g = setup(s, [('Summer Half', '2027-06-12', '13.109')], vol=150, long=60, days=3, cut=3)
    for n in range(1, 6): ran(g, n, "x.t==='long'?45:true")
    g = s.open(c, APP, monday(6)); a = saved(g); go(g, 'backup')
    with g.expect_download() as d: g.click('[data-a=export]')
    f = s.files / 'paul.json'; d.value.save_as(f); n = s.open(s.phone(), APP + '#backup', monday(6)); n.set_input_files('#imp', f); n.wait_for_timeout(400); b = saved(n)
    s.check('everything comes along', all(a[k] == b[k] for k in ('cfg', 'done', 'ran', 'frozen'))); s.check('and the new phone gives the same advice', card(n) != '' and card(n) == card(s.open(c, APP, monday(6))))


def sara(s):
    """Sara trains for a trail 50K on four days, with her long run on Sunday"""
    c = s.phone(320); g = s.open(c, APP, DAY1); add_race(g, 'Trail 50K', '2027-09-18', '31.069'); next_step(g); running(g, 240, 90, '12:30'); next_step(g)
    g.click('[data-k=long][data-d="6"]'); s.check('is told which days have tired-legs runs', 'Three times near the end' in text(g) and s.fits(g)); next_step(g); next_step(g); g.wait_for_selector('.wn'); w = weeks(g)
    s.check('builds a base, then to 4 hours', w[0]['phase'] == 'prep' and max(x['long'] for x in w) == 240); s.check('moving the long run to Sunday keeps four running days', len(saved(g)['cfg']['lay']['run']) == 4)


if __name__ == '__main__':
    run([maria, dan, linda, kevin, tom, priya, jess, marcus, amy, rosa, omar, nina, ben, lee, paul, sara])
