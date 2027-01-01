"""Run Plan in the browser. Run with: python3 tests/run_plan_app.py"""
import json, re
from browser import ANDROID, IPHONE, run

APP, DAY1 = 'run-plan/', '2026-12-28'  # a Monday
text = lambda g: g.inner_text('#app').replace('\xa0', ' ')
error = lambda g: g.inner_text('#err') if g.locator('#err').count() else ''
saved = lambda g: json.loads(g.evaluate("localStorage['trainplan.v1']"))


def go(g, screen):
    g.evaluate('s=>location.hash=s', screen); g.wait_for_timeout(200)


def pick_date(g, field, iso):
    y, m, _ = iso.split('-')
    if g.get_attribute('#' + field, 'aria-expanded') != 'true': g.click('#' + field)
    g.select_option(f'#{field}-c [data-cal=y]', label=y); g.select_option(f'#{field}-c [data-cal=m]', str(int(m)))
    g.click(f'#{field}-c [data-v="{iso}"]')


def add_race(g, name, date, distance, priority='A'):
    g.click('[data-a=raceNew]'); g.fill('#rn', name); pick_date(g, 'rd', date); g.select_option('#rk', distance)
    g.click(f'[data-a=pri][data-v={priority}]'); g.click('[data-a=raceSave]')


def add_goal(g, distance):
    g.click('[data-a=goalNew]'); g.click(f'[data-a=gk][data-v="{distance}"]'); g.click('[data-a=goalSave]')


def next_step(g):
    g.click('[data-b=next]'); g.wait_for_timeout(150)


def running(g, volume, long='', pace='12:00'):
    g.fill('#vol', str(volume))
    if long != '': g.fill('#lng', str(long))
    g.fill('#pace', pace); g.click('[data-a=log][data-v=true]')


def finish_setup(g):
    for _ in range(3): next_step(g)
    g.wait_for_selector('.wn')


def first_screen(s):
    """The first screen"""
    for name, options in (('Android', {'user_agent': ANDROID}), ('iPhone', {'user_agent': IPHONE}), ('small phone', {'user_agent': ANDROID, 'width': 320})):
        g = s.open(s.phone(**options), APP, DAY1); y = lambda q: g.locator(q).first.bounding_box()['y']
        s.check(f'{name}: asks what you are training for', 'What are you training for?' in text(g) and s.fits(g))
        go(g, 'menu'); s.check(f'{name}: menu has no groups before there is a plan', not g.locator('#drawer .mh:visible').count() and g.is_visible('[data-nav=races]')); g.keyboard.press('Escape'); g.wait_for_timeout(200)
        s.check(f'{name}: no Next until there is a goal', g.locator('[data-b=next]').count() == 0)
        s.check(f'{name}: install card is in the right place', (y('#ins') < y('.pk')) == (name == 'iPhone'))
    g = s.open(s.phone(installed=True), APP, DAY1)
    s.check('installed: no install card', g.locator('#ins').count() == 0)


def beginner(s):
    """A first 5K from zero, without a race"""
    c = s.phone(); g = s.open(c, APP, DAY1); add_goal(g, '3.107'); next_step(g); g.fill('#vol', '0'); note = g.inner_text('#bk')
    s.check('explains the 12-week program and the walking check', '12-week Beginner Runner Program' in note and 'walk comfortably for 30 minutes' in note)
    running(g, 0); next_step(g)
    s.check('three runs are preselected', g.inner_text('[data-a=preset].on') == '3 runs')
    g.click('[data-a=preset][data-v="4"]'); s.check('four runs: says the program needs three', 'Pick 3 runs to follow it' in text(g)); g.click('[data-a=preset][data-v="3"]')
    next_step(g); s.check('review shows the goal day', 'goal day Sat, Mar 20, 2027' in text(g) and 'run for run' in text(g)); next_step(g); g.wait_for_selector('.wn')
    s.check('week 1 gives the interval count', '14 × 30 sec run with 1 min walk · 20 min' in text(g) and 'That’s 30 min and about 1.7 mi in all' in text(g))
    plan = json.dumps(saved(g)); g.close()

    g = s.open(c, APP, '2027-01-20'); g.click('[data-a=hold]'); s.check('repeating a week moves the goal day back', saved(g)['cfg']['races'][0]['date'] == '2027-03-27')
    g.click('[data-a=hold]'); s.check('undoing it moves the day back again', saved(g)['cfg']['races'][0]['date'] == '2027-03-20')
    go(g, 'races'); g.click('[data-a=raceEdit]'); g.click('[data-a=goalRace]'); g.fill('#rn', 'Spring 5K'); pick_date(g, 'rd', '2027-05-01'); g.click('[data-a=raceSave]'); g.click('[data-b=save]'); g.wait_for_timeout(300)
    races = saved(g)['cfg']['races']; s.check('a real race takes the place of the goal', len(races) == 1 and races[0]['name'] == 'Spring 5K' and not races[0].get('nr'), error(g))
    g.evaluate("p=>localStorage['trainplan.v1']=p", plan); g.close()

    g = s.open(c, APP, '2027-03-20'); s.check('goal day', 'Run 40 min without a break' in text(g)); g.locator('.it.race .chk').click(); g.close()
    g = s.open(c, APP, '2027-03-31'); s.check('well done', 'You did it. You’re ready for a 5K.' in text(g)); g.click('.note a'); g.wait_for_timeout(200)
    add_goal(g, '26.219'); s.check('a marathon has to wait', 'half marathon first' in error(g)); g.click('[data-a=gk][data-v="6.214"]'); g.click('[data-a=goalSave]'); g.click('[data-b=save]'); g.wait_for_timeout(300)
    s.check('the next goal continues the plan', [r['mi'] for r in saved(g)['cfg']['races']] == [3.107, 6.214], error(g))


def race_plan(s):
    """A half marathon, with check-offs, calendar, print, and backup"""
    c = s.phone(); g = s.open(c, APP, DAY1); add_race(g, 'Spring Half', '2027-04-24', '13.109'); add_race(g, 'Tune-up 10K', '2027-03-20', '6.214', 'C')
    next_step(g); next_step(g); s.check('asks for your running', 'how much you run' in error(g)); running(g, 165, 60); finish_setup(g)
    s.check('header shows the next race', 'Next race: Tune-up 10K' in g.inner_text('#sync'))
    g.locator('.chk').first.click(); s.check('check-off is saved', len(saved(g)['done']) == 1)
    go(g, 'menu'); names = [x.strip() for x in g.locator('#drawer .mh, #drawer [data-nav]').all_inner_texts()]
    s.check('menu: groups, names, and order', names == ['Follow', 'This week', 'Full plan', 'Race day', 'Change my plan', 'My races', 'Running and strength', 'Training days', 'App', 'Export and backup', 'User guide', 'Install this app'], names)
    for v, title in (('raceplans', 'Race day'), ('races', 'My races'), ('start', 'Running and strength'), ('layout', 'Training days'), ('backup', 'Export and backup')):
        go(g, 'menu'); g.click(f'[data-nav={v}]'); g.wait_for_timeout(200); s.check(f'menu: {title} opens its page', g.inner_text('#app .st') == title and s.fits(g))
    go(g, 'raceplans'); s.check('a race plan for every race', 'Spring Half' in text(g) and 'Tune-up 10K' in text(g))
    g.evaluate('window.print=()=>{}'); go(g, 'plan'); g.click('[data-a=print]'); page = g.evaluate("document.querySelector('#print').textContent")
    s.check('print', 'Spring Half' in page and not re.search('undefined|NaN', page)); tip = 'Choose Landscape in the print screen'; one = tip in text(g) and s.fits(g); go(g, 'backup'); s.check('both PDF buttons say to choose Landscape', one and tip in text(g) and s.fits(g)); go(g, 'plan')
    go(g, 'backup')
    with g.expect_download() as d: g.click('[data-a=ics]')
    cal = open(d.value.path(), newline='').read(); s.check('calendar', cal.startswith('BEGIN:VCALENDAR') and 'undefined' not in cal and all(len(l.encode()) <= 75 for l in cal.split('\r\n')))
    with g.expect_download() as d: g.click('[data-a=export]')
    f = s.files / 'backup.json'; d.value.save_as(f); plan = saved(g)
    for app in ('run-plan', 'training-plan'):  # backups from before the name change still work
        data = json.loads(f.read_text()); data['app'] = app; f.write_text(json.dumps(data))
        n = s.open(s.phone(), APP + '#backup', DAY1); n.set_input_files('#imp', f); n.wait_for_timeout(400); s.check(f'import a {app} backup', saved(n)['cfg']['races'] == plan['cfg']['races'])


def pdf_walks(s):
    """The printout includes the walks before and after a run"""
    show = "document.querySelector('#print tbody').innerText || document.querySelector('#print tbody').textContent"
    g = s.open(s.phone(), APP, DAY1); add_goal(g, '3.107'); next_step(g); running(g, 0); finish_setup(g); g.evaluate('window.print=()=>{}'); go(g, 'plan'); g.click('[data-a=print]')
    want = g.evaluate("()=>Engine.allWeeks(JSON.parse(localStorage['trainplan.v1'])).weeks.flatMap(w=>w.days).flatMap(d=>d.it).map(i=>(i.d||'').match(/Walk \\d+ min before and after/)?.[0]).filter(Boolean)")
    got = re.findall(r'Walk \d+ min before and after', g.evaluate(show)); s.check('every run that has them, with the right minutes', got == want and len(want) >= 36, (len(got), len(want)))
    s.check('the goal run too', re.search(r'without a break\s*Walk 5 min', g.evaluate(show)) is not None)
    g = s.open(s.phone(), APP, DAY1); add_race(g, 'Half', '2027-06-12', '13.109'); next_step(g); running(g, 165, 60); finish_setup(g); g.evaluate('window.print=()=>{}'); go(g, 'plan'); g.click('[data-a=print]')
    s.check('and none for a runner without walk breaks', 'before and after' not in g.evaluate(show))


def run_walk_times(s):
    """Run/walk outside the 12-week program: every time on the page matches the intervals, and there are no walks before and after"""
    g = s.open(s.phone(), APP, DAY1); add_race(g, 'Marathon', '2027-06-12', '26.219'); next_step(g); g.select_option('#rw', '3'); running(g, 180, 80); finish_setup(g)
    runs = r'(\d+) × 3 min run with 1 min walk · (\d+) min'; mins = lambda t: sum(int(n) * k for n, k in zip(re.findall(r'\d+', t), (60, 1) if 'h' in t else (1,)))
    g.locator('button.q').first.click(); planned = re.search(runs, text(g))[2]
    s.check('logging starts from the interval total', g.input_value('#ranv') == planned and 'but not the walks' not in text(g), (g.input_value('#ranv'), planned))
    g.click('[data-a=ranSave]'); s.check('and saving it unchanged counts as planned', not saved(g).get('ran') and len(saved(g)['done']) == 1)
    seen = off = 0; bad = []; saw = ''
    for _ in range(20):
        t = text(g).replace('\u00a0', ' '); saw += t; tiles = [x.replace('\u00a0', ' ') for x in g.locator('.tile b').all_inner_texts()]; each = [int(m) for _, m in re.findall(runs, t)]
        long = re.search(r'Long run\s+' + runs, t)
        if long and not g.locator('.it.race').count():
            seen += 1; off += int(long[2]) % 5 != 0
            if mins(tiles[0]) != sum(each) or mins(tiles[1]) != int(long[2]): bad.append((tiles, each))
        g.click('[data-a=wk][data-v="1"]')
    s.check('the week and long run match the intervals', seen >= 10 and off and not bad, (seen, off, bad[:2]))
    s.check('no walks before and after', 'before and after' not in saw and 'in all' not in saw and re.search(r'Easy enough to chat\. About \d+\.\d mi\.', saw) is not None)
    old = saved(g); wk = g.evaluate("()=>Engine.allWeeks(JSON.parse(localStorage['trainplan.v1'])).weeks[0]")
    for d in wk['days']:
        for i in d['it']:
            if i['t'] in ('run', 'long'): i['d'] = 'Walk 5 min before and after.' if i['t'] == 'run' else 'Keep it easy. Walk 5 min before and after.'
    old['frozen'] = [wk]; old['cfg']['start'] = g.evaluate("s=>Engine.addD(s,7)", wk['start'])
    g.evaluate("p=>localStorage.setItem('trainplan.v1',JSON.stringify(p))", old); g.reload(); g.wait_for_timeout(500)
    s.check('a week saved with the old walks loses them', 'before and after' not in text(g) and 'Easy enough to chat.' in text(g), text(g)[:300])


def logging(s):
    """Logging what was run"""
    c = s.phone(); g = s.open(c, APP, DAY1); add_race(g, 'Spring Half', '2027-04-24', '13.109'); next_step(g); running(g, 165, 60); finish_setup(g)
    s.check('future runs can be checked off but not timed', g.locator('button.q').count() <= 1)
    g = s.open(c, APP, '2027-01-03'); run = g.locator('button.q').first; key = run.get_attribute('data-k'); planned = run.inner_text()
    run.click(); s.check('asks how long, filled in with the plan', 'How long did you run?' in text(g) and g.input_value('#ranv').isdigit() and g.evaluate("document.activeElement.id") == 'ranv' and s.fits(g))
    g.fill('#ranv', 'abc'); g.click('[data-a=ranSave]'); s.check('asks again for something else', 'such as 45' in g.inner_text('#ranerr') and key not in saved(g)['done'])
    g.fill('#ranv', '0'); g.click('[data-a=ranSave]'); s.check('zero is a missed run', 'leave it unchecked' in g.inner_text('#ranerr'))
    g.fill('#ranv', '12'); g.keyboard.press('Enter'); one = g.locator(f'button.q[data-k="{key}"]')
    s.check('saves the minutes and checks it off', saved(g)['ran'] == {key: {'m': 12}} and saved(g)['done'] == {key: 1} and 'Ran 12 min · planned' in one.inner_text())
    g.reload(); g.wait_for_selector('.wn'); s.check('kept after a reload', 'Ran 12 min' in text(g))
    one.click(); g.keyboard.press('Escape'); s.check('Escape closes it', g.locator('#ranv').count() == 0 and 'Ran 12 min' in text(g))
    go(g, 'backup')
    with g.expect_download() as d: g.click('[data-a=export]')
    f = s.files / 'logged.json'; d.value.save_as(f); n = s.open(s.phone(), APP + '#backup', DAY1); n.set_input_files('#imp', f); n.wait_for_timeout(400); s.check('a backup keeps it', saved(n)['ran'] == {key: {'m': 12}})
    go(g, 'week'); g.locator(f'.chk[data-k="{key}"]').click(); s.check('unchecking clears it', saved(g)['done'] == {} and not saved(g).get('ran') and one.inner_text() == planned)
    # race week, after short long runs
    g.evaluate("""()=>{const p=JSON.parse(localStorage['trainplan.v1']),ws=Engine.allWeeks(p).weeks;p.done={};p.ran={};
      for(const d of ws.flatMap(w=>w.days))for(const i of d.it)if(d.date<'2027-04-19'&&Engine.RUNS.includes(i.t)){const k=d.date+'|'+i.t;p.done[k]=1;if(i.t==='long')p.ran[k]={m:45}}localStorage['trainplan.v1']=JSON.stringify(p)}""")
    g = s.open(c, APP + '#raceplans', '2027-04-19'); t = text(g)
    s.check('the race plan uses it, and says so', 'That counts what you’ve logged so far' in t and 'and repeat.' in t)
    # miles
    c = s.phone(); g = s.open(c, APP, DAY1); add_race(g, 'Spring Half', '2027-04-24', '13.109'); next_step(g); running(g, 165, 60); finish_setup(g)
    g.evaluate("()=>{const p=JSON.parse(localStorage['trainplan.v1']);p.cfg.by='mi';localStorage['trainplan.v1']=JSON.stringify(p)}")
    g = s.open(c, APP, '2027-01-03'); q = g.locator('button.q').last; k = q.get_attribute('data-k'); q.click(); full = g.input_value('#ranv')
    g.fill('#ranv', '2.5'); g.click('[data-a=ranSave]'); s.check('miles', saved(g)['ran'][k] == {'m': 30, 'mi': 2.5} and 'Ran 2.5 mi · planned' in text(g))
    g.locator(f'button.q[data-k="{k}"]').click(); g.fill('#ranv', full); g.click('[data-a=ranSave]'); s.check('the planned distance is a plain check-off', k not in saved(g).get('ran', {}) and saved(g)['done'][k] == 1)
    g = s.open(s.phone(width=320), APP, DAY1); add_race(g, 'Spring Half', '2027-04-24', '13.109'); next_step(g); running(g, 165, 60); finish_setup(g)
    if g.locator('button.q').count(): g.locator('button.q').first.click()
    s.check('fits a small phone', s.fits(g))


def falling_behind(s):
    """Adjusting the plan to what was run"""
    def log(g, before, skip=''):
        g.evaluate("""([to,skip])=>{const p=JSON.parse(localStorage['trainplan.v1']);p.done={};p.ran={};for(const d of Engine.allWeeks(p).weeks.flatMap(w=>w.days))for(const i of d.it)if(d.date<to&&Engine.RUNS.includes(i.t)&&!(skip&&d.date>=skip))p.done[d.date+'|'+i.t]=1;localStorage['trainplan.v1']=JSON.stringify(p)}""", [before, skip])
    c = s.phone(); g = s.open(c, APP, DAY1); add_race(g, 'Spring Half', '2027-04-24', '13.109'); next_step(g); running(g, 165, 60); finish_setup(g)
    log(g, '2027-02-22'); g = s.open(c, APP, '2027-02-22'); s.check('nothing when runs went as planned', g.locator('#bh').count() == 0)
    log(g, '2027-02-22', '2027-02-08'); g = s.open(c, APP, '2027-02-22'); t = g.inner_text('#bh'); s.check('asks after two weeks off', 'Adjust your plan' in t and 'two weeks' in t and 'If you adjust' in t and 'Spring Half' in t, t); s.check('fits', s.fits(g) and not re.search('undefined|NaN', t))
    before = saved(g); g.click('#bh [data-v=keep]'); s.check('keeping the plan changes nothing', g.locator('#bh').count() == 0 and saved(g)['cfg'] == before['cfg'])
    g = s.open(c, APP, '2027-03-01'); s.check('asks again after another week without a run', 'Have you been away?' in g.inner_text('#bh')); g.evaluate("()=>{const p=JSON.parse(localStorage['trainplan.v1']);for(const d of Engine.allWeeks(p).weeks.flatMap(w=>w.days))for(const i of d.it)if(d.date>='2027-02-22'&&d.date<'2027-03-08'&&Engine.RUNS.includes(i.t))p.done[d.date+'|'+i.t]=1;localStorage['trainplan.v1']=JSON.stringify(p)}")
    g = s.open(c, APP, '2027-03-08'); s.check('quiet for three weeks when they’re running', g.locator('#bh').count() == 0)
    c = s.phone(); g = s.open(c, APP, DAY1); add_race(g, 'Spring Half', '2027-04-24', '13.109'); next_step(g); running(g, 165, 60); finish_setup(g); log(g, '2027-02-22', '2027-02-08'); g = s.open(c, APP, '2027-02-22'); done = saved(g)['done']
    g.click('#bh [data-v=go]'); p = saved(g); s.check('adjusting keeps the log and finished weeks', g.locator('#bh').count() == 0 and p['done'] == done and len(p['frozen']) == 8 and p['cfg']['races'][0]['date'] == '2027-04-24')
    g.reload(); g.wait_for_selector('.wn'); s.check('kept after a reload', saved(g)['cfg'] == p['cfg'] and 'Week 9 of' in text(g))
    # a month without a check-off
    for answer in ('go', 'ran'):
        c = s.phone(); g = s.open(c, APP, DAY1); add_race(g, 'Spring Half', '2027-04-24', '13.109'); next_step(g); running(g, 165, 60); finish_setup(g); log(g, '2027-03-15', '2027-02-15'); g = s.open(c, APP, '2027-03-15'); t = g.inner_text('#bh')
        s.check('asks after a month off', 'Have you been away?' in t and 'four weeks' in t and '50%' in t and s.fits(g), t); before = saved(g); g.click(f'#bh [data-v={answer}]')
        s.check('been away: adjusts' if answer == 'go' else 'been running: the plan stays', g.locator('#bh').count() == 0 and (saved(g)['cfg'] == before['cfg']) == (answer == 'ran'))
        if answer == 'ran': g = s.open(c, APP, '2027-03-22'); s.check('and it does not ask again', g.locator('#bh').count() == 0)
    c = s.phone(); g = s.open(c, APP, DAY1); add_race(g, 'Spring Half', '2027-04-24', '13.109'); next_step(g); running(g, 165, 60); finish_setup(g); log(g, '2027-03-15', '2027-03-15'); g.evaluate("()=>{const p=JSON.parse(localStorage['trainplan.v1']);for(const k in p.done)if(k>='2027-02-01')delete p.done[k];localStorage['trainplan.v1']=JSON.stringify(p)}")
    g = s.open(c, APP, '2027-03-15'); s.check('longer than that: start from current running', 'Update my running' in g.inner_text('#bh') and g.locator('#bh [data-v=go]').count() == 0)
    g = s.open(c, APP, '2027-04-19'); s.check('race week: do not catch up', 'don’t try to catch up' in g.inner_text('#bh')); go(g, 'raceplans'); s.check('and the race plan says so', 'That counts what you’ve logged so far' in text(g) and 'run 2 min, walk 1 min' in text(g) and 'undefined' not in text(g))
    # an easy week every third week
    c = s.phone(320); g = s.open(c, APP, DAY1); add_race(g, 'Spring Half', '2027-04-24', '13.109'); next_step(g); running(g, 165, 60); next_step(g); g.click('[data-a=cut][data-v="3"]'); s.check('easy week choice fits', s.fits(g)); next_step(g); next_step(g); g.wait_for_selector('.wn'); s.check('is saved', saved(g)['cfg']['cut'] == 3)
    go(g, 'layout'); g.click('[data-a=cut][data-v="4"]'); g.click('[data-b=save]') if g.locator('[data-b=save]').count() else next_step(g); g.wait_for_timeout(200); s.check('and can be changed back', 'cut' not in saved(g)['cfg'])
    # the 12-week program
    c = s.phone(); g = s.open(c, APP, DAY1); add_race(g, 'Spring Quarter', '2027-04-24', '6.214'); next_step(g); g.fill('#vol', '0'); g.fill('#pace', '12:00'); g.click('[data-a=log][data-v=true]'); finish_setup(g)
    log(g, '2027-02-15', '2027-02-08'); g = s.open(c, APP, '2027-02-15'); t = g.inner_text('#bh'); s.check('the program repeats a week', 'Repeat last week?' in t and 'Program ends' in t, t)
    g.click('#bh [data-v=go]'); s.check('repeats it', '· repeat' in text(g) and g.locator('#bh').count() == 0 and saved(g)['cfg']['hold'] == {'2027-02-15': True})


def without_logging(s):
    """Someone who doesn't log"""
    c = s.phone(); g = s.open(c, APP, DAY1); add_race(g, 'Fall Half', '2027-07-10', '13.109'); next_step(g); running(g, 165, 60); finish_setup(g)
    week = g.evaluate("""()=>{const p=JSON.parse(localStorage['trainplan.v1']);p.cfg.lay=Engine.suggest(p.cfg.prog,3);p.cfg.preset=3;const from=Engine.goodWeeks(p,'2027-01-25')[0];
      p.cfg.next={from,lay:Engine.suggest(p.cfg.prog,4)};p.done={};localStorage['trainplan.v1']=JSON.stringify(p);return from}""")
    g = s.open(c, APP, week); t = text(g)
    s.check('is asked about the fourth day, not told runs were missed', 'Have you been running steadily on three days' in t and 'I’d wait' not in t and ' of 9' not in t and s.fits(g), t[:900])
    s.check('is not asked to adjust', g.locator('#bh').count() == 0)
    g.evaluate("w=>{const p=JSON.parse(localStorage['trainplan.v1']),d=Engine.allWeeks(p).weeks.flatMap(w=>w.days).filter(d=>d.date<w&&d.it.some(i=>i.t==='long')).pop();p.done[d.date+'|long']=1;localStorage['trainplan.v1']=JSON.stringify(p)}", week)
    g = s.open(c, APP, week); s.check('someone who logs still sees the count', 'I’d wait' in text(g) and 'You finished 1 of' in text(g), text(g)[:900])


def miles(s):
    """A plan in miles"""
    c = s.phone(320); g = s.open(c, APP, DAY1); add_race(g, 'Spring Half', '2027-04-24', '13.109'); add_race(g, 'Tune-up 10K', '2027-03-20', '6.214', 'C'); next_step(g)
    s.check('minutes are preselected', g.inner_text('[data-a=by].on') == 'Minutes'); running(g, 165, 60, '10:00'); g.click('[data-a=by][data-v=mi]')
    s.check('choosing miles explains the pace, and fits a small phone', 'Your miles come from this pace' in text(g) and s.fits(g)); next_step(g); next_step(g)
    s.check('review is in miles', re.search(r'Longest run\s+12 mi', text(g), re.I) is not None and s.fits(g), text(g)[:300]); next_step(g); g.wait_for_selector('.wn')
    s.check('runs show miles, with the time', '6 mi · about 1 h' in text(g) and s.fits(g)); before = text(g)
    g.evaluate('window.print=()=>{}'); go(g, 'plan'); s.check('full plan is in miles', 'long 12 mi' in text(g) and s.fits(g)); g.click('[data-a=print]')
    s.check('print is in miles', 'Long run: 6 mi' in g.evaluate("document.querySelector('#print').textContent"))
    go(g, 'raceplans'); s.check('race plans are in miles', re.search(r'month before is about \d+ mi', text(g)) is not None and not re.search('undefined|NaN', text(g)))
    go(g, 'backup')
    with g.expect_download() as d: g.click('[data-a=ics]')
    s.check('calendar is in miles', 'Long run: 6 mi' in open(d.value.path(), newline='').read())
    with g.expect_download() as d: g.click('[data-a=export]')
    f = s.files / 'miles.json'; d.value.save_as(f); n = s.open(s.phone(), APP + '#backup', DAY1); n.set_input_files('#imp', f); n.wait_for_timeout(400); s.check('a backup keeps the choice', text(n) == before)
    g.close(); g = s.open(c, APP, '2027-01-13'); long = r'Long run\s+([\d.]+) mi · about'; old = float(re.search(long, text(g))[1]); go(g, 'start'); g.fill('#pace', '12:00'); g.click('[data-b=save]'); g.wait_for_timeout(300); go(g, 'week')
    s.check('a slower pace means fewer miles from this week on', float(re.search(long, text(g))[1]) < old); now = text(g)
    for _ in range(2): g.click('[data-a=wk][data-v="-1"]')
    s.check('finished weeks keep their miles', '6 mi · about 1 h' in text(g)); go(g, 'start'); g.click('[data-a=by][data-v=min]'); g.click('[data-b=save]'); g.wait_for_timeout(300); go(g, 'week')
    s.check('switching back to minutes', 'by' not in saved(g)['cfg'] and re.search(r'\d min · about [\d.]+ mi', text(g)) is not None and text(g) != now)
    g = s.open(s.phone(), APP, DAY1); add_goal(g, '3.107'); next_step(g); running(g, 0)
    s.check('a 5K has no choice of miles', g.locator('[data-a=by]').count() == 0)


def base(s):
    """The base a longer race needs"""
    c = s.phone(320); g = s.open(c, APP, DAY1); add_race(g, 'Soon Marathon', '2027-04-24', '26.219'); next_step(g)
    s.check('says what base a marathon needs', '3 h and 15 miles a week, with a long run of 1 h 30 min and 6 miles' in text(g) and s.fits(g)); running(g, 90, 40); next_step(g)
    s.check('not enough time: stops, with the earliest date', 'There isn’t enough time before Soon Marathon' in error(g) and 'July' in error(g) and s.fits(g), error(g))
    running(g, 180, 90); next_step(g); s.check('with the base, it goes on', 'Plan your week' in text(g))
    c = s.phone(320); g = s.open(c, APP, DAY1); add_race(g, 'Fall Marathon', '2027-09-25', '26.219'); next_step(g); running(g, 90, 40); next_step(g); next_step(g)
    s.check('enough time: base weeks come first', 'weeks build your base first' in text(g) and 'Building your base' in text(g) and s.fits(g)); next_step(g); g.wait_for_selector('.wn')
    s.check('week 1 says so', 'Building your base' in text(g)); go(g, 'races'); g.click('[data-a=raceNew]'); g.fill('#rn', 'Spring Half'); pick_date(g, 'rd', '2027-03-20'); g.select_option('#rk', '13.109'); g.click('[data-a=pri][data-v=A]'); g.click('[data-a=raceSave]'); before = saved(g); g.click('[data-b=save]'); g.wait_for_timeout(300)
    s.check('a new goal too soon is refused, and the plan is kept', 'There isn’t enough time before Spring Half' in error(g) and saved(g) == before, error(g))
    for date, name in (('2027-06-26', 'soon'), ('2027-12-04', 'later')):  # a 10K first doesn't get around it
        g = s.open(s.phone(320), APP, DAY1); add_race(g, 'Spring 10K', '2027-03-20', '6.214'); add_race(g, 'Big Marathon', date, '26.219'); next_step(g); running(g, 120, 45); next_step(g)
        if name == 'soon': s.check('a marathon too soon after a 10K is refused', 'enough time between Spring 10K and Big Marathon' in error(g) and s.fits(g), error(g))
        else: next_step(g); s.check('with enough time, base weeks come before the second race', 'your base before Big Marathon' in text(g) and s.fits(g), error(g) or text(g)[:500])
    g = s.open(s.phone(), APP, DAY1); add_goal(g, '13.109'); next_step(g); running(g, 0); s.check('a half from zero starts with the 12-week program', '12-week Beginner Runner Program' in g.inner_text('#bk')); next_step(g); next_step(g)
    s.check('and the goal day leaves time for both', 'Sat, Jun 26, 2027' in text(g), text(g)[:400])


def run_walk(s):
    """Three days from zero, and keeping walk breaks"""
    g = s.open(s.phone(320), APP, DAY1); add_race(g, 'Fall Half', '2027-07-10', '13.109'); next_step(g); running(g, 0); s.check('from zero: says a fourth day can come later', 'add it after the program' in g.inner_text('#bk')); next_step(g)
    s.check('from zero: three runs are preselected', g.inner_text('[data-a=preset].on') == '3 runs'); g.click('[data-a=preset][data-v="4"]'); next_step(g)
    s.check('from zero: four runs are stopped, and it says why', 'uses three running days' in error(g) and s.fits(g), error(g)); g.click('[data-a=preset][data-v="3"]'); s.check('a fourth day can be planned for later', 'Add a fourth running day later?' in text(g))
    g.click('[data-a=nx][data-v=yes]'); next_step(g); s.check('and the plan is built around it', 'Four running days start' in text(g) or 'four' in text(g).lower(), text(g)[:400]); next_step(g); g.wait_for_selector('.wn'); s.check('it still starts with the program', '12-week program' in text(g))
    g = s.open(s.phone(320), APP, DAY1); add_race(g, 'Spring Half', '2027-04-24', '13.109'); next_step(g); running(g, 150, 60); g.select_option('#rw', '4')
    s.check('run/walk: keeps the breaks unless you say so', g.inner_text('[data-a=rwk].on') == 'Keep run/walk' and 'stays the same through race day' in g.inner_text('#rwh') and s.fits(g))
    g.click('[data-a=rwk][data-v=false]'); s.check('building to continuous is a choice', 'moves up one interval' in g.inner_text('#rwh')); g.click('[data-a=rwk][data-v=true]'); finish_setup(g); s.check('the plan uses the interval', 'run with 1 min walk' in text(g) and saved(g)['cfg']['rwk'] is True)
    g = s.open(s.phone(), APP, DAY1); add_race(g, 'Spring Half', '2027-07-10', '13.109'); next_step(g); g.select_option('#rw', '0'); running(g, 0); s.check('zero after picking an interval still gives the program', '12-week Beginner Runner Program' in g.inner_text('#bk') and g.inner_text('[data-a=rwk].on') == 'Build to continuous', g.inner_text('#bk')[:200])


def marathon_and_50k(s):
    """Long-run caps, the fifth day, and the 50K"""
    g = s.open(s.phone(), APP, DAY1); add_race(g, 'Big One', '2027-06-12', '26.219'); s.check('marathon: says where the long run stops', 'tops out at 20 miles or 3 1/2 hours' in text(g)); next_step(g); running(g, 300, 90); next_step(g)
    s.check('marathon: four runs, with five as a choice', g.inner_text('[data-a=preset].on') == '4 runs' and 'Pick 5 only if' in text(g)); s.check('slow marathon: suggests a fifth day', 'a fifth easy day would help' in text(g))
    for width in (320, 390):
        c = s.phone(width); g = s.open(c, APP, DAY1); g.click('[data-a=raceNew]'); s.check('no terrain question for a half', 'Where is it?' not in text(g))
        g.fill('#rn', 'First Ultra'); pick_date(g, 'rd', '2027-06-12'); g.select_option('#rk', '31.069'); s.check('50K: asks trail or road', g.inner_text('[data-a=tr].on') == 'Trail' and s.fits(g)); g.click('[data-a=raceSave]')
        s.check('50K: explains the plan', '22 miles or 4 hours' in text(g) and s.fits(g)); next_step(g); running(g, 0); next_step(g); s.check('50K: not from zero', 'too big a first step' in error(g)); running(g, 240, 90); next_step(g)
        note = g.locator('.note').first
        s.check('four days: leave Sunday open, with dates', 'leave Sunday open' in note.inner_text() and 'Apr 11 (45 min)' in note.inner_text() and s.fits(g), note.inner_text())
    g.click('[data-k=long][data-d="3"]'); s.check('Thursday long run: leave Friday open', 'leave Friday open' in note.inner_text()); g.click('[data-a=preset][data-v="5"]'); s.check('five days: already built in', 'already in this week' in note.inner_text())
    for d in (6, 0): g.click(f'[data-k=run][data-d="{d}"]')
    s.check('Monday to Thursday and Saturday: takes a run off', 'takes off one of your other runs' in note.inner_text()); g.click('[data-a=preset][data-v="4"]'); next_step(g); next_step(g); g.wait_for_selector('.wn')
    for _ in range(14): g.click('[data-a=wk][data-v="1"]')
    s.check('tired-legs week', 'Tired-legs run' in text(g) and 'every 30 minutes' in text(g)); go(g, 'raceplans'); s.check('50K race plan', 'time on your feet' in text(g) and 'cutoff times' in text(g))


def hills(s):
    """The flat or hills note on speed workouts"""
    c = s.phone(320); g = s.open(c, APP, DAY1); add_race(g, 'Spring 10K', '2027-03-20', '6.214'); next_step(g); running(g, 150, 50); next_step(g); g.click('[data-a=preset][data-v="4"]')
    if not g.locator('[data-k=q].on').count(): g.click('[data-k=q][data-d="2"]')
    next_step(g); next_step(g); g.wait_for_selector('.wn'); hard = easier = 0; wrong = []
    for _ in range(11):
        for t in g.locator('.it').all_inner_texts():
            if not t.startswith('Speed workout'): continue
            want = bool(re.search(r'× [12] min hard', t)); hard += want; easier += not want
            if want != ('Flat or hills:' in t) or not s.fits(g): wrong.append(t)
        g.click('[data-a=wk][data-v="1"]')
    s.check('only hard 1 and 2 min repeats offer hills', hard and easier and not wrong, (hard, easier, wrong)); go(g, 'backup')
    with g.expect_download() as d: g.click('[data-a=ics]')
    s.check('the calendar has the note too', 'Flat or hills' in open(d.value.path(), newline='').read().replace('\r\n ', ''))


def moved_day(s):
    """A planned fourth day in a week that isn't good anymore"""
    c = s.phone(320); g = s.open(c, APP, DAY1); add_race(g, 'Fall Half', '2027-11-13', '13.109'); add_race(g, 'Spring 10K', '2027-04-24', '6.214', 'B'); next_step(g); running(g, 0); next_step(g); g.click('[data-a=nx][data-v=yes]'); next_step(g); next_step(g); g.wait_for_selector('.wn')
    s.check('no note when the week is good', g.locator('#nm').count() == 0); good = saved(g)['cfg']['next']['from']
    late = g.evaluate("w=>{const p=JSON.parse(localStorage['trainplan.v1']),d=Engine.addD(w,7);p.cfg.next.from=d;localStorage['trainplan.v1']=JSON.stringify(p);return d}", good)
    g.close(); g = s.open(c, APP, DAY1); t = g.inner_text('#nm'); s.check('moves it to the closest week, and says so', saved(g)['cfg']['next']['from'] == good and saved(g)['nm'] == {'was': late, 'to': good} and 'moved to the week of' in t and s.fits(g), t)
    g.close(); g = s.open(c, APP, DAY1); s.check('the note stays until it is read', g.locator('#nm').count() == 1)
    g.click('[data-a=nm][data-v=go]'); g.wait_for_selector('#nxw'); s.check('Change the week opens Training days, with the new week picked', g.input_value('#nxw') == good and 'nm' not in saved(g))
    g.click('[data-b=cancel]'); g.wait_for_selector('.wn'); s.check('and the note is gone', g.locator('#nm').count() == 0)


def program_names(s):
    """No run in the 12-week program is called a long run"""
    c = s.phone(320); g = s.open(c, APP, DAY1); add_race(g, 'Fall Half', '2027-11-13', '13.109'); next_step(g); running(g, 0); finish_setup(g); go(g, 'week'); g.wait_for_selector('.wn'); bad = []
    for i in range(12):
        t = text(g)
        if '12-week program' not in t or 'Long run' in t or 'ongest' in t or t.count('Easy run') < 3 or not s.fits(g): bad.append((i + 1, t[:300]))
        g.click('[data-a=wk][data-v="1"]')
    s.check('program weeks have easy runs only', not bad, bad[:2]); tile = g.locator('.tile small').first.inner_text(); g.click('[data-a=wk][data-v="-1"]'); s.check('the total says Run/walk while there are walk breaks', (g.locator('.tile small').first.inner_text(), tile) == ('Run/walk', 'Running')); g.click('[data-a=wk][data-v="1"]'); s.check('the first long run comes after it', 'Long run' in text(g) and 'Longest run' not in text(g))
    g.evaluate('window.print=()=>{}'); go(g, 'plan'); s.check('the full plan fits', s.fits(g) and 'longest' not in text(g)); g.click('[data-a=print]')
    rows = g.evaluate("[...document.querySelectorAll('#print tbody tr')].map(r=>r.textContent)"); s.check('and so does the PDF', not any('Long run' in r for r in rows if '12-week program' in r) and any('Long run' in r for r in rows))


def two_copies(s):
    """Two copies open, a damaged plan, and old plans"""
    c = s.phone(); g = s.open(c, APP, DAY1); add_race(g, 'Half', '2027-04-24', '13.109'); next_step(g); running(g, 120, 45); finish_setup(g); z = s.open(c, APP, DAY1)
    g.locator('.chk').nth(1).click(); z.wait_for_timeout(300); s.check('a check-off shows in the other copy', z.locator('.it.done').count() == 1)
    old = saved(g); old['cfg']['lay'].update(run=[0, 1, 2, 3, 5], xt=[4]); old['cfg']['preset'] = 5; del old['cfg']['log']
    g.evaluate("p=>localStorage['trainplan.v1']=JSON.stringify(p)", old); g.reload(); g.wait_for_selector('.wn'); s.check('an older five-day week is kept', saved(g)['cfg']['lay']['run'] == [0, 1, 2, 3, 5])
    g.evaluate("localStorage['trainplan.v1']='{oops'"); g.goto('about:blank'); g.goto(s.url + APP); g.wait_for_timeout(300); s.check('a damaged plan is set aside', g.evaluate("localStorage['trainplan.v1.bad']") == '{oops' and 'couldn’t be read' in text(g))


def after_update(s):
    """Saved races are checked after an update"""
    def setup(date, volume, long, distance='13.109', day=DAY1, pace='12:00'):
        c = s.phone(320); g = s.open(c, APP, DAY1); add_race(g, 'Fall Half', date, '6.214'); next_step(g); running(g, volume, long, pace); finish_setup(g)
        s.check('a new plan shows no card', g.locator('#rv').count() == 0)
        p = saved(g); p['cfg']['races'][0]['mi'] = float(distance)  # a goal from before the base check has no mark on it
        del p['rv']
        g.evaluate("p=>localStorage['trainplan.v1']=JSON.stringify(p)", p); g.close(); return c, s.open(c, APP, day), p
    c, g, p = setup('2027-11-13', 0, 0); card = g.inner_text('#rv')
    s.check('from zero: offers the 12-week program, and says what changes', 'Your plan now' in card and 'If you rebuild' in card and 'The 12-week Beginner Runner Program' in card and 'Run/walk, moving up a step at a time' in card and 'Either way' in card and s.fits(g), card)
    g.click('[data-a=rv][data-v=go]'); g.wait_for_timeout(200); s.check('rebuilding starts the program', '12-week program' in text(g) and g.locator('#rv').count() == 0)
    c, g, p = setup('2027-11-13', 80, 30); s.check('below the base: offers base weeks', re.search(r'\d+ weeks to build your base', g.inner_text('#rv')) is not None, g.inner_text('#rv'))
    c, g, p = setup('2027-11-13', 165, 60); s.check('with the base, the plan is the same, so no card', g.locator('#rv').count() == 0, g.locator('#rv').count() and g.inner_text('#rv'))
    c, g, p = setup('2027-10-16', 45, 15, '31.069', '2027-01-13', '8:00'); g.locator('.chk').first.click(); card = g.inner_text('#rv')
    s.check('a plan that gets there too late: offers more weeks to build it', 'Rebuild your plan' in card and re.search(r'\d+ weeks to build your base', card) is not None and 'too late' in card and s.fits(g), card)
    s.check('nothing has changed yet', saved(g)['cfg'] == p['cfg']); done = saved(g)['done']; g.click('[data-a=rv][data-v=go]'); g.wait_for_timeout(200); q = saved(g)
    s.check('updating adds base weeks, and keeps finished weeks and check-offs', 'Building your base' in text(g) and len(q['frozen']) == 2 and q['done'] == done and g.locator('#rv').count() == 0)
    g.close(); g = s.open(c, APP, '2027-01-13'); s.check('the card is gone for good', g.locator('#rv').count() == 0)
    c, g, p = setup('2027-03-20', 80, 30); s.check('too soon: says so, and doesn’t offer an update', 'isn’t a good fit yet' in g.inner_text('#rv') and g.locator('[data-v=go]').count() == 0 and s.fits(g), g.inner_text('#rv'))
    g.click('[data-a=rv][data-v=keep]'); q = saved(g); s.check('the runner can keep the plan', q['cfg'] == p['cfg'] and g.locator('#rv').count() == 0)
    q['rv']['v'] -= 1; g.evaluate("p=>localStorage['trainplan.v1']=JSON.stringify(p)", q); g.close(); g = s.open(c, APP, DAY1); s.check('the next update doesn’t repeat it', g.locator('#rv').count() == 0 and saved(g)['rv']['v'] > q['rv']['v'])
    q['rv']['t'] -= 30; g.evaluate("p=>localStorage['trainplan.v1']=JSON.stringify(p)", q); g.close(); g = s.open(c, APP, DAY1); s.check('says when an update changed the longest run', 'Your longest run is now' in g.inner_text('#rv'))


def guide(s):
    """The user guide"""
    g = s.open(s.phone(320), APP + '#guide', DAY1)
    for i in range(g.locator('.gd').count()):
        if not g.locator('.gd').nth(i).evaluate('e=>e.open'): g.locator('.gd summary').nth(i).click()
    s.check('fits a small phone with every topic open', s.fits(g))
    for link in g.evaluate("[...document.querySelectorAll('#app a')].map(a=>a.getAttribute('href'))"):
        if link.startswith('../'): s.check('page exists: ' + link, (s.folder / (link[3:].strip('/') + '.html')).exists() or (s.folder / link[3:]).is_dir())


def notes(s):
    """Notes"""
    c = s.phone(); g = s.open(c, APP, DAY1); add_race(g, 'Half', '2027-04-24', '13.109'); next_step(g); running(g, 120, 45); finish_setup(g); g.close()
    g = s.open(c, APP, '2027-01-06'); s.check('only on today and past runs', 0 < g.locator('[data-a=nt]').count() < g.locator('.it').count() and all(k[:10] <= '2027-01-06' for k in g.locator('[data-a=nt]').evaluate_all('x=>x.map(b=>b.dataset.k)')))
    key = g.locator('[data-a=nt]').first.get_attribute('data-k'); box = f'[data-a=nt][data-k="{key}"]'; g.click(box); s.check('the box is ready to type in', g.evaluate('document.activeElement.id') == 'ntx'); g.fill('#ntx', 'Calf <b>tight'); g.locator('.chk').nth(2).click()
    s.check('checking off something else keeps what you typed', g.input_value('#ntx') == 'Calf <b>tight'); g.click('[data-a=ntSave]'); s.check('saved, and shown', saved(g)['notes'] == {key: 'Calf <b>tight'} and 'Calf <b>tight' in text(g) and s.fits(g)); s.check('the run isn’t checked off by it', key not in saved(g)['done'])
    g.click(box); g.fill('#ntx', 'Changed'); g.click('[data-a=ntNo]'); s.check('Cancel keeps the old one', saved(g)['notes'][key] == 'Calf <b>tight'); weeks = lambda: g.evaluate("JSON.stringify(JSON.parse(localStorage['trainplan.v1']).cfg)")
    was = weeks(); g.click(box); g.fill('#ntx', 'Calf tight'); g.click('[data-a=ntSave]'); s.check('the plan doesn’t change', weeks() == was)
    go(g, 'layout'); g.click('[data-a=preset][data-v="4"]'); g.click('[data-b=save]'); g.wait_for_timeout(300); go(g, 'week'); s.check('a new layout keeps it', saved(g).get('notes') == {key: 'Calf tight'} and 'Calf tight' in text(g)); g.close()
    g = s.open(c, APP, '2027-01-20'); s.check('weeks later too', saved(g)['notes'] == {key: 'Calf tight'}); g.evaluate("""()=>{const p=JSON.parse(localStorage['trainplan.v1']);p.notes['2027-01-19|speed']='On a day without that run';p.notes.x='bad';p.notes['2027-01-18|run']={};localStorage['trainplan.v1']=JSON.stringify(p)}"""); g.reload(); g.wait_for_timeout(300)
    s.check('a note shows even if its run is gone', 'On a day without that run' in text(g) and 'from an earlier version of this day' in text(g)); go(g, 'backup')
    with g.expect_download() as d: g.click('[data-a=export]')
    f = s.files / 'notes.json'; d.value.save_as(f); n = s.open(s.phone(), APP, '2027-01-20'); go(n, 'backup'); n.set_input_files('#imp', f); n.wait_for_timeout(400); s.check('in a backup, without damaged ones', len(saved(n)['notes']) == 2, saved(n).get('notes'))
    lost = '[data-a=nt][data-k="2027-01-19|speed"]'; n.click(lost); n.fill('#ntx', ' '); n.click('[data-a=ntSave]'); s.check('clearing it deletes it', len(saved(n)['notes']) == 1 and n.locator(lost).count() == 0)


def old_address(s):
    """The old Training Plan address"""
    c = s.phone(); g = s.open(c, 'training-plan/#guide', DAY1); g.wait_for_timeout(400); s.check('a browser goes to the new address', g.url.endswith('/run-plan/#guide'), g.url)
    c = s.phone(installed=True, user_agent=ANDROID); g = s.open(c, 'training-plan/', DAY1); s.check('the installed app explains how to switch', 'Training Plan is now Run Plan' in g.inner_text('body') and 'open Chrome' in g.inner_text('body') and s.fits(g))
    c.add_init_script("Object.defineProperty(navigator,'standalone',{get:()=>true})"); g = s.open(c, 'training-plan/', DAY1); g.evaluate("""localStorage['trainplan.v1']='{"cfg":{}}'"""); g.reload(); g.wait_for_timeout(200)
    with g.expect_download() as d: g.click('#save')
    s.check('an iPhone can export a backup first', d.value.suggested_filename.startswith('run-plan-'))


def updates(s):
    """Automatic updates"""
    c = s.phone(); g = s.open(c, APP, DAY1); add_race(g, 'Half', '2027-04-24', '13.109'); next_step(g); running(g, 120, 45); finish_setup(g); before = saved(g)
    page = s.folder / 'run-plan/index.html'; original = page.read_text(); now = int(re.search(r'>Version (\d+)<', original)[1]); back = "document.dispatchEvent(new Event('visibilitychange'))"
    s.check('version numbers match', f"run-plan-v{now}'" in (s.folder / 'run-plan/sw.js').read_text())
    page.write_text(original.replace(f'>Version {now}<', f'>Version {now + 1}<')); at = lambda t: g.clock.set_fixed_time(f'2026-12-28T{t}:00-05:00')
    try:
        g.evaluate(back); g.wait_for_timeout(500); s.check('not checked within the hour', f'Version {now}' in g.locator('.ver').text_content())
        at('14:30'); g.evaluate(back); g.wait_for_timeout(1500); s.check('updates by itself, and keeps the plan', f'Version {now + 1}' in g.locator('.ver').text_content() and all(saved(g)[k] == before[k] for k in ('cfg', 'frozen', 'done')))
        s.check('nothing to report, so no card', g.locator('#rv').count() == 0)
        go(g, 'layout'); page.write_text(original.replace(f'>Version {now}<', f'>Version {now + 2}<')); at('17:00'); g.evaluate(back); g.wait_for_timeout(1000)
        s.check('asks first during a change', f'Version {now + 1}' in g.locator('.ver').text_content() and g.is_visible('#updGo'))
    finally: page.write_text(original)


if __name__ == '__main__':
    run([first_screen, beginner, race_plan, pdf_walks, run_walk_times, logging, falling_behind, without_logging, miles, base, run_walk, marathon_and_50k, hills, moved_day, program_names, notes, two_copies, after_update, guide, old_address, updates])
