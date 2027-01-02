"""The Strength Log in the browser. Run with: python3 tests/strength_log_app.py"""
import json, re, time
from browser import run

APP, DAY, NOW = 'strength-log/', 864e5, int(time.time() * 1000)
text = lambda g: g.inner_text('#app')
title = lambda g: g.inner_text('.st')
wait = lambda g, ms=250: g.wait_for_timeout(ms)
stored = lambda g, key: json.loads(g.evaluate("k=>localStorage['strlog.'+k]||'{}'", key))
history = lambda g: [w for w in stored(g, 'sessions').values() if w.get('end') and not w.get('gone')]


def go(g, screen):
    g.click('#menuBtn'); g.click(f'[data-nav={screen}]'); wait(g)


def twice(g, button):
    """buttons that ask you to tap again"""
    g.click(button); g.click(button); wait(g)


def workout(days_ago, key, name, exercise, sets):
    """a finished workout. sets are (weight, reps)"""
    t = int(NOW - days_ago * DAY)
    return {'id': str(t), 'v': 2, 'unit': 'lb', 't': t, 'end': t + 2400000, 'k': key, 'title': name,
            'sl': [{'n': exercise, 'opt': 0, 'logs': {exercise: {'ww': '', 'wu': [], 'sets': [{'w': w, 'r': r, 'd': True} for w, r in sets]}}}]}


def start(s, *past, phone=None):
    """the log on Heavy Tier 2, with these workouts in it"""
    g = s.open(phone or s.phone(), APP)
    g.evaluate("""x=>{localStorage['strlog.sessions']=JSON.stringify(Object.fromEntries(x.map(w=>[w.id,w])));
      localStorage['strlog.prefs']=JSON.stringify({prog:'hv',lvl:{bw:'t1',hv:'p2'},bar:45,unit:'lb'})}""", list(past))
    g.reload(); wait(g, 400); return g


def link(g, s, code):
    g.goto('about:blank'); g.goto(s.url + APP + '#do=' + code); wait(g, 400)


SQUATS = workout(5, 'hv-p2-1', 'Heavy Tier 2 · Lift 1', 'Back squat', [('135', '8')] * 3)


def logging(s):
    """Logging a workout"""
    c = s.phone(); g = start(s, SQUATS, phone=c); s.check('home fits', s.fits(g)); g.click('[data-k=hv-p2-1]'); wait(g)
    s.check('starts from the last weights', g.input_value('#ww0_0') == '135', g.input_value('#ww0_0')); g.locator('#sl0 [data-a=chk]').first.click(); wait(g, 900)
    g.reload(); wait(g, 400); s.check('an open workout survives a reload', 'In progress' in g.inner_text('[data-k=hv-p2-1]')); g.click('[data-k=hv-p2-1]'); wait(g); s.check('with its sets', g.locator('.row.done').count() == 1)
    g.click('[data-b=finish]'); wait(g, 400)
    if g.locator('#ask [data-k=no]').count() and g.is_visible('#ask'): g.click('#ask [data-k=no]'); wait(g, 400)
    s.check('finished workout is in history', len(history(g)) == 2, len(history(g)))
    g.click('[data-k=hv-p2-1]'); wait(g)
    for i in range(3): g.fill(f'#w0_0_{i}', '140'); g.fill(f'#r0_0_{i}', '8')
    g.click('[data-b=finish]'); wait(g); s.check('asks about sets typed but not checked', g.is_visible('#ask')); g.click('#ask [data-k=yes]'); wait(g, 400); s.check('counts them', len(history(g)) == 3)
    g.goto('about:blank'); g.goto(s.url + APP + '#install'); wait(g, 400); s.check('the install link opens the install steps', 'Install this app' in g.inner_text('#app'))

def more_weight(s):
    """The button that suggests more weight"""
    def button(g, key): g.click(f'[data-k={key}]'); wait(g, 400); h = g.locator('[data-a=hint]'); return h.first.inner_text() if h.count() else ''
    g = start(s, SQUATS, phone=s.phone(320)); s.check('says why, and what to try', button(g, 'hv-p2-1') == 'You hit 8 reps on every set. Try 140–145 lb.' and s.fits(g))
    g.click('[data-a=hint]'); wait(g); s.check('a tap fills in the lower one', g.input_value('#ww0_0') == '140')
    g = start(s, workout(5, 'hv-p2-1', 'Heavy Tier 2 · Lift 1', 'Back squat', [('135', '8'), ('135', '8'), ('135', '7')])); s.check('not after a set that fell short', button(g, 'hv-p2-1') == '')
    w = workout(5, 'hv-p2-1', 'Heavy Tier 2 · Lift 1', "Farmer's carry", [('50', '40')] * 3); w['sl'][0]['n'] = "Farmer's or suitcase carry"
    g = start(s, w); s.check('a carry counts yards', button(g, 'hv-p2-1').startswith('You hit 40 yards on every set. Try 55'), button(g, 'hv-p2-1') if g.locator('[data-k=hv-p2-1]').count() else text(g)[:200])


def each_side(s):
    """Left and right"""
    g = start(s, workout(4, 'hv-p2-1', 'Heavy Tier 2 · Lift 1', 'Single-leg RDL', [('35', '8')] * 3)); g.click('[data-k=hv-p2-1]'); wait(g); q = '#sl2 '
    s.check('one-leg lifts have L and R', g.locator(q + '[data-a=l]').count() == g.locator(q + '[data-a=rt]').count() == 3); s.check('two-leg lifts have one box', g.locator('#sl0 [data-a=l]').count() == 0 and g.locator('#sl0 [data-a=r]').count() == 3)
    g.locator(q + '[data-a=chk]').first.click(); s.check('one tap logs both sides', g.input_value('#l2_0_0') == g.input_value('#rt2_0_0') == '8')
    g.fill('#l2_0_1', '10'); g.fill('#rt2_0_1', '7'); g.locator(q + '[data-a=chk]').nth(1).click(); g.click('[data-b=finish]'); wait(g, 400)
    if g.is_visible('#ask'): g.click('#ask [data-k=no]'); wait(g, 400)
    go(g, 'history'); s.check('history shows each side', 'L10 R7' in text(g)); weak = [x for w in history(g) for e in w['sl'] for l in e['logs'].values() for x in l['sets'] if x.get('l') == '10']
    s.check('the weaker side is the one that counts', weak and weak[0]['r'] == '7', weak)


def links_from_run_plan(s):
    """Links from Run Plan"""
    g = start(s, SQUATS)
    for code, name, words in (('hv-p2-1', 'Heavy Tier 2 · Lift 1', ''), ('hv-p2-1.half', 'Heavy Tier 2 · Lift 1', 'Lighter week'), ('hv-ess.nojump', 'Heavy · Runner essentials', ''), ('bw-t2-a.half', 'Bodyweight Tier 2 · Day A', '')):
        link(g, s, code); s.check(code, title(g) == name and words in text(g), title(g))
        if code == 'hv-ess.nojump': s.check('no jumps when it says so', 'Pogo' not in text(g))
        g.click('[data-b=discard]'); wait(g)
    page = (s.folder / 'run-plan/index.html').read_text(); keys = set(re.findall(r"k:'((?:hv|bw)-[a-z0-9-]+)'", (s.folder / 'strength-log/index.html').read_text()))
    s.check('Run Plan still links here', 'logDo' in page and len(keys) > 5, len(keys))


def notes(s):
    """Notes"""
    c = s.phone(); g = start(s, SQUATS, phone=c); opened = lambda: list(stored(g, 'sessions').values())
    add = lambda where: g.locator(where + ' [data-a=ntOpen]').first.click()
    g.click('[data-k=hv-p2-1]'); wait(g); s.check('no old note yet', g.locator('.nl').count() == 0); g.fill('#ww0_0', '140'); g.locator('#sl0 [data-a=chk]').first.click()
    add('#sl0'); s.check('the box is ready to type in', g.evaluate("document.activeElement.id") == 'ntx'); g.fill('#ntx', 'Rack at <b>hole 9'); wait(g, 900)
    s.check('saves as you type', any('hole 9' in json.dumps(w) for w in opened())); g.locator('#sl0 [data-a=chk]').nth(1).click(); s.check('checking off a set keeps it', g.input_value('#ntx') == 'Rack at <b>hole 9')
    add('#sl1'); s.check('one box at a time', g.locator('#ntx').count() == 1 and 'Rack at <b>hole 9' in g.inner_text('#sl0')); g.click('[data-a=ntDone]')
    g.locator('.wno [data-a=ntOpen]').click(); g.fill('#ntx', 'Slept badly'); g.click('[data-a=ntDone]'); s.check('Done goes back to the link', g.evaluate("document.activeElement.dataset.a") == 'ntOpen' and s.fits(g))
    g.reload(); wait(g, 400); g.click('[data-k=hv-p2-1]'); wait(g); s.check('survives a reload', 'hole 9' in text(g) and 'Slept badly' in text(g)); g.click('[data-b=finish]'); wait(g, 400)
    if g.is_visible('#ask'): g.click('#ask [data-k=no]'); wait(g, 400)
    s.check('home says it has notes', '2 notes' in text(g)); g.click('[data-k=hv-p2-1]'); wait(g); s.check('shows next time, above the sets', 'hole 9' in g.inner_text('#sl0 .nl')); g.click('[data-a=home]'); wait(g)
    go(g, 'history'); s.check('history shows the workout note', 'Slept badly' in text(g)); g.locator('.hw2').first.click(); wait(g); s.check('both are in the workout', 'hole 9' in text(g) and 'Slept badly' in text(g) and s.fits(g))
    g.locator('[data-a=ntOpen]').first.click(); g.fill('#ntx', ''); g.click('[data-a=ntDone]'); wait(g, 900); s.check('clearing it deletes it', 'Slept badly' not in json.dumps(opened()))
    g.locator('.dx [data-a=ntOpen]').first.click(); g.fill('#ntx', 'Hole 10'); wait(g, 900); g.reload(); wait(g, 400); s.check('edited in history', 'Hole 10' in json.dumps(opened()))
    go(g, 'progress'); g.click('[data-n="Back squat"]'); wait(g); s.check('with the exercise’s history', 'Hole 10' in text(g)); go(g, 'backup')
    with g.expect_download() as d: g.click('[data-a=export]')
    f = s.files / 'notes.json'; d.value.save_as(f); n = s.open(s.phone(), APP); go(n, 'backup'); n.set_input_files('#imp', f); wait(n, 500); s.check('in a backup', 'Hole 10' in json.dumps(stored(n, 'sessions')))
    old = workout(30, 'hv-p2-1', 'Heavy Tier 2 · Lift 1', 'Back squat', [('135', '8')] * 3); g = start(s, old, phone=s.phone(320)); g.click('[data-k=hv-p2-1]'); wait(g); g.locator('.wno [data-a=ntOpen]').click(); g.fill('#ntx', 'Skipped, sore shoulder'); g.click('[data-b=finish]'); wait(g, 400)
    s.check('a workout with only a note is kept', len(history(g)) == 2 and 'Note only' in text(g) and s.fits(g)); g.click('[data-k=hv-p2-1]'); wait(g); s.check('but isn’t counted as a workout', 'Welcome back' in text(g))
    bad = dict(SQUATS, note={'x': 1}); g = start(s, bad); go(g, 'history'); s.check('a damaged note doesn’t lose the workout', 'Back squat' in text(g))


def add_exercise(s):
    """Adding an exercise during a workout"""
    def add(g, name, when):
        g.click('[data-a=addx]'); g.wait_for_selector('.xr'); g.fill('#xq', name); g.click(f'.xr button[aria-label="Add {name}"]'); said = g.inner_text('#addp')
        if when: g.click(f'#addq [data-k={when}]'); wait(g, 400)
        return said
    names = lambda g: [x.split('\n')[0].rstrip('i') for x in g.locator('.hw').all_inner_texts()]
    opened = lambda g: [w for w in stored(g, 'sessions').values() if not w.get('end')]
    mine = lambda g, w='Lift 1': [[x['n'] for x in v['sl']] for v in stored(g, 'my').get('w', {}).values() if v['d'] == w]
    EX = 'Hammer curl'

    # today only
    c = s.phone(320); g = start(s, SQUATS, phone=c); g.click('[data-k=hv-p2-1]'); wait(g); n = g.locator('.sl').count(); g.locator('#sl0 [data-a=chk]').first.click(); rest = g.inner_text('#rest')
    g.click('[data-a=addx]'); g.wait_for_selector('.xr'); s.check('the list opens, and fits', title(g) == 'Add exercise' and s.fits(g)); g.fill('#xq', 'Back squat'); s.check('can’t add one that’s already there', g.locator('.xr button[aria-label="Added: Back squat"]').is_disabled())
    g.click('[data-a=back]'); wait(g); s.check('going back changes nothing', g.locator('.sl').count() == n and g.locator('.row.done').count() == 1)
    said = add(g, EX, None); s.check('says what Every time does', 'always stays as written' in said and 'My Heavy Tier 2' in said and s.fits(g), said); g.click('#addq [data-k=x]'); s.check('Cancel stays on the list', not g.is_visible('#addq') and title(g) == 'Add exercise'); g.click('[data-a=back]'); wait(g)
    add(g, EX, 'day'); s.check('added last, and on screen', g.locator('.sl').count() == n + 1 and EX in g.inner_text(f'#sl{n}') and g.locator(f'#sl{n}').bounding_box()['y'] < 500 and s.fits(g)); s.check('sets and rest timer kept', g.locator('.row.done').count() == 1 and rest != '' and g.inner_text('#rest')[:4] == rest[:4], (rest, g.inner_text('#rest')))
    s.check('no program was made', not stored(g, 'my').get('p')); g.fill(f'#ww{n}_0', '25'); g.fill(f'#r{n}_0_0', '11'); g.locator(f'#sl{n} [data-a=chk]').first.click(); wait(g, 900)
    g.reload(); wait(g, 400); g.click('[data-k=hv-p2-1]'); wait(g); s.check('survives a reload', g.input_value(f'#r{n}_0_0') == '11' and 'for today only' in g.inner_text(f'#sl{n}'))
    g.click('[data-b=finish]'); wait(g, 400); go(g, 'history'); s.check('in history', EX in text(g) and '25 × 11' in text(g)); g.locator('.hw2').first.click(); wait(g); s.check('and in the workout', '25 × 11' in text(g)); go(g, 'progress'); s.check('and in progress, with est. 1RM', '25 lb × 11' in g.inner_text(f'[data-n="{EX}"]') and '1RM' in g.inner_text(f'[data-n="{EX}"]'))
    go(g, 'backup')
    with g.expect_download() as d: g.click('[data-a=export]')
    f = s.files / 'added.json'; d.value.save_as(f); b = s.open(s.phone(), APP); go(b, 'backup'); b.set_input_files('#imp', f); wait(b, 500); s.check('in a backup', any(x.get('add', {}).get('n') == EX for w in history(b) for x in w['sl']))
    go(g, 'home'); g.click('[data-k=hv-p2-1]'); wait(g); s.check('gone next time', EX not in names(g)); add(g, EX, 'day'); s.check('remembers the weight', g.input_value(f'#ww{n}_0') == '25')
    g.click(f'#sl{n} [data-a=xdel]'); wait(g); s.check('removes', EX not in names(g)); add(g, EX, 'day'); g.locator(f'#sl{n} [data-a=chk]').first.click(); g.click(f'#sl{n} [data-a=xdel]'); wait(g); s.check('asks first if it has sets', EX in names(g)); g.click(f'#sl{n} [data-a=xdel]'); wait(g); s.check('then removes', EX not in names(g))

    # your own, and a lighter week
    link(g, s, 'hv-p2-2.half'); g.click('[data-a=addx]'); g.wait_for_selector('.xr'); g.click('[data-a=m-own-new]'); g.fill('#on', 'Sled <b>push'); g.fill('[data-f=r]', '10'); g.locator('[data-f=sd]').check(); g.click('[data-a=m-own-add]'); g.click('#addq [data-k=day]'); wait(g, 400)
    s.check('your own, one side at a time', 'Sled <b>push' in text(g) and g.locator('.sl').last.locator('[data-a=l]').count() > 0); s.check('fewer sets in a lighter week', g.locator('.sl').last.locator('.row').count() == 1); g.click('[data-a=addx]'); wait(g, 400); g.fill('#xq', 'sled <'); s.check('it’s in the list after that', g.locator('.xr').count() == 1)

    # every time, from a workout as written
    g = start(s, SQUATS); g.click('[data-k=hv-p2-1]'); wait(g); g.locator('#sl0 [data-a=chk]').first.click(); add(g, EX, 'all'); p = stored(g, 'my')['p']
    s.check('makes one copy, with the exercise', len(p) == 1 and p[0]['name'] == 'My Heavy Tier 2' and mine(g) and mine(g)[0][-1] == EX, p); s.check('says so, and keeps the sets', 'to your program' in g.inner_text(f'#sl{n}') and g.locator('.row.done').count() == 1)
    add(g, 'Dead bug', 'all'); s.check('a second one goes in the same copy', len(stored(g, 'my')['p']) == 1 and len(mine(g)) == 1 and len(mine(g)[0]) == n + 2, mine(g))
    g.click('[data-a=home]'); wait(g); s.check('the open workout is still easy to find', g.locator('.resume').count() == 1 and s.fits(g)); g.click('.resume button'); wait(g); s.check('and opens', g.locator('.row.done').count() == 1); g.click('[data-b=finish]'); wait(g, 400)
    g.locator('.wk').nth(2).click(); wait(g); s.check('there next time', title(g) == 'My Heavy Tier 2 · Lift 1' and EX in names(g), title(g)); g.click('[data-b=discard]'); wait(g)
    link(g, s, 'hv-p2-1'); s.check('from Run Plan too', EX in names(g))
    said = add(g, 'Wall sit', 'all'); s.check('your own workout changes in place', 'always stays' not in said and len(stored(g, 'my')['p']) == 1 and mine(g)[0][-1] == 'Wall sit', said)
    g.click('[data-b=discard]'); g.locator('#bar [data-b=discard]').click(); wait(g); g.locator('.wk').nth(0).click(); wait(g); add(g, 'Wall sit', 'all'); s.check('a workout still as written in your copy is customized', len(stored(g, 'my')['p']) == 1 and mine(g, 'Core') and mine(g, 'Core')[0][-1] == 'Wall sit', stored(g, 'my').get('p'))

    # the original, when there's a hidden copy
    g = start(s, SQUATS); g.click('[data-a=m-copy]'); wait(g); go(g, 'programs'); g.locator('[data-a=on][data-v^=my-]').uncheck(); wait(g); go(g, 'home'); g.click('[data-a=prog][data-v=hv]'); wait(g); g.click('[data-k=hv-p2-1]'); wait(g); add(g, EX, 'all'); p = stored(g, 'my')['p']; s.check('uses a copy that’s turned off, and turns it on', len(p) == 1 and mine(g)[0][-1] == EX and stored(g, 'prefs')['on'][p[0]['id']], p)
    w = workout(2, 'hv-p2-1', 'Heavy Tier 2 · Lift 1', 'Back squat', [('135', '8')]); w['sl'][0]['add'] = {'n': 7}; g = start(s, w); go(g, 'history'); s.check('a damaged one doesn’t lose the workout', 'Back squat' in text(g))


def own_programs(s):
    """Copying a program, building one, and the exercise list"""
    c = s.phone(); g = start(s, SQUATS, phone=c); g.click('[data-a=m-copy]'); wait(g)
    s.check('a copy has every workout, and the tier in its name', g.locator('.ecard').count() == 5 and g.input_value('#pn') == 'My Heavy Tier 2'); s.check('the tier is in the data too', stored(g, 'my')['p'][0]['base'] == 'hv-p2')
    g.locator('.ecard').nth(2).locator('[data-a=m-own]').click(); wait(g); g.locator('#ex0 [data-m=s]').select_option('4,4'); g.fill('#ex0 [data-m=r]', '5-7'); g.locator('#ex0 [data-m=r]').blur()
    g.click('[data-a=m-pick]'); g.wait_for_selector('.xr'); count = len(json.loads((s.folder / 'strength-log/exercises.json').read_text())['list'])
    s.check('the whole exercise list', g.locator('.xr').count() == count and s.fits(g), g.locator('.xr').count()); g.fill('#xq', 'goblet sq'); s.check('search', g.locator('.xr').count() == 1); g.fill('#xq', '')
    g.click('[data-a=m-own-new]'); g.fill('#on', 'Sled <b>lunge'); g.fill('[data-f=r]', '8'); g.locator('[data-f=sd]').check(); g.click('[data-a=m-own-add]'); wait(g); g.click('[data-a=back]'); wait(g); g.click('[data-a=back]'); wait(g); g.click('[data-a=back]'); wait(g)
    g.locator('.wk').nth(2).click(); wait(g); s.check('uses the change', '4 × 5–7' in g.inner_text('#sl0 .tgt') and title(g) == 'My Heavy Tier 2 · Lift 1', title(g)); s.check('your own exercise, one side at a time', 'Sled <b>lunge' in text(g) and g.locator('.sl').last.locator('[data-a=l]').count() > 0); g.click('[data-b=discard]'); wait(g)
    link(g, s, 'hv-p2-1.half'); s.check('a Run Plan link opens your version', title(g) == 'My Heavy Tier 2 · Lift 1', title(g)); g.click('[data-b=discard]'); wait(g); link(g, s, 'hv-ess'); s.check('and the original when you haven’t changed it', title(g) == 'Heavy · Runner essentials'); g.click('[data-b=discard]'); wait(g)
    go(g, 'programs'); g.click('.big[data-a=m-new]'); wait(g); g.click('[data-a=m-from][data-v=""]'); g.fill('#nn', 'Travel'); g.click('[data-a=m-create]'); wait(g); s.check('a blank program', g.locator('.ecard').count() == 0 and g.input_value('#pn') == 'Travel')
    g.set_viewport_size({'width': 320, 'height': 700}); s.check('fits a small phone', s.fits(g))


def settings_and_history(s):
    """Settings, history, progress, and backup"""
    c = s.phone(); g = start(s, SQUATS, workout(9, 'bw-t1-r', 'Bodyweight Tier 1 · Runner essentials', 'Full side plank with top-leg raise', [('', '30')]), phone=c)
    g.click('#menuBtn'); names = [x.strip() for x in g.locator('#drawer .mh, #drawer [data-nav]').all_inner_texts()]; g.keyboard.press('Escape'); wait(g)
    s.check('menu: groups, names, and order', names == ['Train', 'Workouts', 'History', 'Progress', 'Programs', 'App', 'Settings', 'Backup', 'User guide', 'Install this app'], names)
    go(g, 'settings'); s.check('settings has the bar weight and units, not programs', g.is_visible('#barw') and g.locator('[data-a=on]').count() == 0 and s.fits(g))
    go(g, 'programs'); g.locator('[data-a=on][data-v=bw]').uncheck(); wait(g); s.check('the last program can’t be turned off', g.locator('[data-a=on][data-v=hv]').is_disabled())
    go(g, 'history'); s.check('history keeps programs that are off', 'Bodyweight Tier 1' in text(g) and s.fits(g)); s.check('a renamed exercise follows', 'Full side plank with leg raise' in text(g) and 'top-leg' not in text(g)); go(g, 'progress'); s.check('progress', 'Back squat' in text(g)); go(g, 'backup')
    with g.expect_download() as d: g.click('[data-a=export]')
    f = s.files / 'log.json'; d.value.save_as(f); n = s.open(s.phone(), APP); go(n, 'backup'); n.set_input_files('#imp', f); wait(n, 500); s.check('import a backup', len(history(n)) == 2); n.set_input_files('#imp', f); wait(n, 500); s.check('no doubles', len(history(n)) == 2)
    many = [workout(i, 'hv-p2-1', 'Heavy Tier 2 · Lift 1', 'Back squat', [('135', '8')] * 3) for i in range(1, 700, 2)]; g = start(s, *many); t = time.time(); go(g, 'history'); s.check('350 workouts open quickly', time.time() - t < 3, round(time.time() - t, 1))


def two_copies(s):
    """Two copies open, and damaged data"""
    c = s.phone(); a = start(s, phone=c); z = s.open(c, APP); z.locator('[data-a=start]').first.click(); z.locator('[data-a=chk]').first.click(); z.click('[data-b=finish]'); wait(z, 400)
    if z.is_visible('#ask'): z.click('#ask [data-k=no]')
    wait(z, 700); a.locator('[data-a=start]').nth(1).click(); a.locator('[data-a=chk]').first.click(); wait(a, 900); s.check('both copies’ workouts are kept', len(stored(a, 'sessions')) == 2, len(stored(a, 'sessions')))
    g = start(s, SQUATS); g.evaluate("localStorage['strlog.my']='{oops'"); g.reload(); wait(g, 400); s.check('damaged programs are set aside', g.evaluate("localStorage['strlog.my.bad']") == '{oops' and g.locator('.wk').count() > 0)


def offline_and_guide(s):
    """Offline use, the guide, and version numbers"""
    c = s.phone(worker=True); g = s.open(c, APP); g.evaluate('navigator.serviceWorker.ready.then(()=>1)'); wait(g, 1500); g.reload(); wait(g, 500); c.set_offline(True); g.reload(); wait(g, 600); s.check('opens offline', g.locator('.wk').count() > 0)
    g.click('[data-a=m-copy]'); wait(g); g.locator('[data-a=m-own]').nth(2).click(); wait(g); g.click('[data-a=m-pick]'); wait(g, 700); s.check('exercise list works offline', g.locator('.xr').count() > 100)
    g = s.open(s.phone(320), APP); go(g, 'guide')
    for i in range(g.locator('.gd').count()):
        if not g.locator('.gd').nth(i).evaluate('e=>e.open'): g.locator('.gd summary').nth(i).click()
    s.check('guide fits a small phone', s.fits(g)); n = re.search(r'>Version (\d+)<', (s.folder / 'strength-log/index.html').read_text())[1]; s.check('version numbers match', f"strength-log-v{n}'" in (s.folder / 'strength-log/sw.js').read_text())


run([logging, more_weight, each_side, links_from_run_plan, notes, add_exercise, own_programs, settings_and_history, two_copies, offline_and_guide])
