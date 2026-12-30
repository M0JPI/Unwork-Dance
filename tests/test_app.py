#!/usr/bin/env python3
"""Presses everything, and checks that nothing breaks and nothing is ever finished.

    python3 tests/test_app.py        needs Google Chrome and: pip install playwright
"""
import functools, http.server, shutil, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
bad = []


def check(name, ok, more=''):
    print(('ok   ' if ok else 'FAIL ') + name + (f'  {more}' if more and not ok else ''))
    ok or bad.append(name)


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(ROOT)))
threading.Thread(target=server.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{server.server_port}/'

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=shutil.which('google-chrome') or shutil.which('chromium'), args=['--no-sandbox', '--autoplay-policy=no-user-gesture-required'])
    cx = b.new_context(viewport={'width': 360, 'height': 740}, has_touch=True)
    pg = cx.new_page()
    errors = []
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.on('console', lambda m: m.type == 'error' and errors.append(m.text))
    pg.goto(URL)
    pg.wait_for_timeout(1200)
    check('Love is the word to begin with, and God is there too', pg.evaluate("App.state().word==='Love'&&HANDS.includes('God')"))
    wide = "Math.max(document.documentElement.scrollWidth,document.getElementById('panel').scrollWidth)<=innerWidth"
    check('Play fits a 360 px phone', pg.evaluate(wide))
    for tab in ('play', 'cabinet'):
        pg.evaluate(f"document.querySelector('header [data-tab={tab}]').click()")
        n = pg.evaluate(f"document.querySelectorAll('#{tab} button').length")
        for i in range(n):
            pg.evaluate(f"document.querySelectorAll('#{tab} button')[{i}]?.click()")
            pg.wait_for_timeout(45)
        check(f'every button in {tab} ({n}) can be pressed', not errors, errors[:3])
        check(f'{tab} still fits', pg.evaluate(wide))
    pg.wait_for_timeout(5200)
    check('planning for every eventuality lets go of itself', pg.evaluate("!Game.on('plan')"))
    check('full control slips off', pg.evaluate("!Game.on('control')"))
    for i in range(12):
        pg.evaluate(f'Game.gate({i})')
        for w in pg.evaluate('WORLDS.map(w=>w.id)')[i % 3::3]:
            pg.evaluate(f"Game.world('{w}')")
            pg.wait_for_timeout(120)
    check('all twelve gates and twelve places draw', not errors, errors[:3])
    check('the numbers are even', pg.evaluate('WORLDS.length') == 12)
    check('every movement moves, all the way round', pg.evaluate("STEPS.every(s=>(M[s.id].figs||[M[s.id]]).every(f=>[...Array(24)].every((_,i)=>{const J=solve(f.f(i/24));return [...J.a,...J.b,...J.l,...J.r,...J.spine,J.head].flat().every(isFinite)})))"))
    check('and every bench, bar and cable can be drawn', pg.evaluate("(()=>{const x=document.createElement('canvas').getContext('2d'),o={ink:'#fff',mark:'#fff',bg:'#000',w:124,h:134};try{for(const s of STEPS)for(const k of ['back','front'])for(let i=0;i<30;i++)M[s.id][k]?.(x,i/30,o);return true}catch(e){return false}})()"))
    check('each has one home, and no gate or colour is empty', pg.evaluate("new Set(STEPS.map(s=>s.id)).size===STEPS.length&&Object.keys(M).length===STEPS.length&&[...Array(48)].every((_,i)=>STEPS.some(s=>s.gate===(i>>2)&&s.hue===i%4&&!M[s.id].figs))"))
    pg.evaluate("document.getElementById('again').click()")
    check('two faeries to begin with', pg.evaluate("Game.on('partner')&&Game.Z.who.faerie"))
    fits = True
    for i in range(48):
        pg.evaluate(f"Game.world('floor');Game.Z.gate={i // 4};Game.Z.course={(i % 4) / 4 + .1}")
        pg.wait_for_timeout(90)
        fits = fits and pg.evaluate(f"(n=>n.step.gate==={i // 4}&&n.step.hue==={i % 4}&&Troupe.list().length===2)(Troupe.now())")
    check('they dance what the gate and the colour ask for', fits)
    pg.wait_for_timeout(100)
    check('the movement is named', pg.evaluate("document.getElementById('mvn').textContent===Troupe.now().step.name&&document.getElementById('mapL').textContent.includes(Troupe.now().step.name)"))
    check('and there is nothing to press that picks one', pg.evaluate("!STEPS.some(s=>[...document.querySelectorAll('button,a,input')].some(b=>b.textContent.trim()===s.name))"))
    pg.evaluate("Game.gate(11);Game.Z.course=.9999")
    pg.wait_for_timeout(900)
    check('after the fourth colour the next gate opens', pg.evaluate('Game.Z.gate===0'))
    for s in pg.evaluate('SHAPES'):
        pg.evaluate(f"Game.coagula('{s}')")
        n = pg.evaluate(f"Art.points('{s}').length")
        check(f'the {s} has a shape', n > 60, n)
    sums = []
    for _ in range(4):
        t = pg.evaluate("document.getElementById('foot').textContent")
        a = [float(x.rstrip('.')) for x in __import__('re').findall(r'\d\.\d\d', t)]
        sums.append(abs(sum(a) - 1) < 1e-9 and min(a) >= 0)
        pg.wait_for_timeout(520)
    check('the sum is one', all(sums))
    pg.evaluate("document.querySelector('header [data-tab=play]').click();document.getElementById('again').click()")
    pg.fill('#letin', 'an old grudge')
    pg.click('#letf button')
    check('what you let go of is cleared, and not stored', pg.evaluate("document.getElementById('letin').value===''&&!JSON.stringify(localStorage).includes('grudge')"))
    pg.fill('#letin', 'I want to die')
    pg.click('#letf button')
    check('something heavy gets a real answer', '116 123' in pg.inner_text('#letd'))
    check('a tap on the wheel leaves no highlight', pg.evaluate("['cv','map'].every(i=>{const s=getComputedStyle(document.getElementById(i));return s.webkitTapHighlightColor==='rgba(0, 0, 0, 0)'&&s.userSelect==='none'})"))
    pg.click('#breathe')
    pg.wait_for_timeout(400)
    check('Breathe makes room for all the words about the dance', pg.evaluate("(p=>{p.scrollTop=0;return document.getElementById('step').getBoundingClientRect().bottom<=innerHeight&&document.getElementById('stage').clientHeight===104})(document.getElementById('panel'))"))
    pg.click('#breathe')
    pg.wait_for_timeout(400)
    check('and gives the wheel back', pg.evaluate("Game.size().round===true"))
    check('the sum is not cut off', pg.evaluate("(e=>e.scrollWidth<=e.clientWidth)(document.getElementById('foot'))"))
    pg.click('#let')
    pg.wait_for_timeout(600)
    check('let go', pg.evaluate("App.state().god&&document.getElementById('let').textContent==='Let Love'"))
    check('the dance box stays, in view', pg.evaluate("(r=>r.height>40&&r.top<innerHeight)(document.getElementById('step').getBoundingClientRect())") and pg.inner_text('#mvn') == pg.evaluate('Troupe.now().step.name'))
    for w, h in ((360, 640), (390, 760), (412, 807), (412, 891)):
        pg.set_viewport_size({'width': w, 'height': h})
        pg.wait_for_timeout(200)
        pg.click('#breathe')
        pg.wait_for_timeout(300)
        q = pg.evaluate("(()=>{const s=document.getElementById('stage').clientHeight,p=document.getElementById('panel').getBoundingClientRect(),c=document.getElementById('step').getBoundingClientRect();return[s,Game.size().round,c.top>=p.top&&c.bottom<=innerHeight,document.body.className]})()")
        check(f'Breathe in Let go has a middle size at {w} by {h}', q[0] >= h * .3 and not q[1] and q[2] and 'mid' in q[3], q)
        pg.click('#breathe')
        pg.wait_for_timeout(200)
        check('then the strip', pg.evaluate("document.getElementById('stage').clientHeight===104"))
        pg.click('#breathe')
        pg.wait_for_timeout(200)
        check('then the wheel', pg.evaluate('Game.size().round===true'))
    pg.click('#breathe')
    pg.wait_for_timeout(200)
    tall = pg.evaluate("document.getElementById('stage').clientHeight")
    pg.click('#mvn')
    pg.wait_for_timeout(200)
    check('the picture grows when the dance box goes', pg.evaluate("document.getElementById('stage').clientHeight") > tall)
    pg.click('#back', force=True) if pg.is_visible('#back') else pg.click('#let')
    pg.wait_for_timeout(200)
    check('taking control brings the wheel back', pg.evaluate("Game.size().round===true&&!document.body.classList.contains('mid')"))
    pg.click('#let')
    pg.wait_for_timeout(300)
    pg.click('#mvn')
    check('a tap puts it away, and still lets go', not pg.is_visible('#step') and pg.evaluate('App.state().god'))
    pg.evaluate('Game.gate(5)')
    pg.wait_for_timeout(400)
    check('and it stays away', not pg.is_visible('#step'))
    pg.click('#menu')
    pg.click('[data-word="the Light"]')
    pg.click('#shut')
    check('the word can be changed', pg.inner_text('#let') == 'Let the Light')
    pg.click('#next')
    check('touching it takes it back', pg.evaluate('!App.state().god'))
    check('and the dance box comes back to its place', pg.is_visible('#step') and pg.evaluate("document.querySelector('#play .now').nextElementSibling.id==='step'"))
    pg.click('#mvn')
    check('where a tap does nothing', pg.is_visible('#step'))
    pg.click('#menu')
    pg.click('#shake')
    pg.wait_for_timeout(500)
    check('the sitting closes', pg.is_visible('#done h2'))
    pg.click('#reopen')
    pg.wait_for_timeout(1400)
    check('and opens again', not pg.is_visible('#done'))
    pg.evaluate('navigator.serviceWorker.ready.then(()=>1)')
    pg.wait_for_timeout(800)
    cx.set_offline(True)
    pg.reload()
    pg.wait_for_timeout(1500)
    pg.click('#menu')
    pg.click('#reload')
    pg.wait_for_timeout(800)
    check('Reload with no connection changes nothing', 'nothing has changed' in pg.inner_text('#reloadSay') and pg.evaluate("caches.keys().then(async k=>k.length===1&&(await (await caches.open(k[0])).keys()).length>20)"))
    pg.reload()
    pg.wait_for_timeout(1500)
    check('it opens with no connection', pg.evaluate("document.querySelectorAll('.lever').length>10&&Object.values(Art.IMG).every(i=>i.naturalWidth>0)"))
    check('it keeps only the word', pg.evaluate("Object.keys(localStorage).join()==='unwork-dance:word'"))
    errors[:] = [e for e in errors if 'Failed to load resource' not in e]  # the one Reload meets with no connection
    check('no errors at all', not errors, errors[:4])
    cx.set_offline(False)
    errors.clear()
    pg.evaluate("caches.keys().then(async k=>{const c=await caches.open(k[0]),u=new URL('alchemy.js',location.href).href,t=await(await c.match(u)).text();await c.put(u,new Response(t+';window.STALE=1',{headers:{'Content-Type':'text/javascript'}}))})")
    stale = "fetch('alchemy.js').then(r=>r.text()).then(t=>t.includes('STALE'))"
    was = pg.evaluate(stale)
    pg.click('#menu')
    pg.click('#reload')
    pg.wait_for_timeout(3000)
    check('Reload replaces an old copy with the newest', was and not pg.evaluate(stale) and pg.evaluate("document.querySelectorAll('.lever').length>10&&!document.getElementById('sheet').open"))
    check('and it is kept for offline again', pg.evaluate("navigator.serviceWorker.ready.then(()=>caches.keys()).then(k=>k.length===1)"))
    check('with no errors', not errors, errors[:3])
    pg = b.new_context(viewport={'width': 412, 'height': 891}, reduced_motion='reduce').new_page()
    pg.goto(URL)
    pg.wait_for_timeout(700)
    ms = pg.evaluate("new Promise(r=>{let n=0,t=performance.now();const f=()=>++n<60?requestAnimationFrame(f):r((performance.now()-t)/60);f()})")
    print(f'     about {ms:.0f} ms a frame here, without a graphics card')
    b.close()
print('\nAll well.' if not bad else f'\n{len(bad)} to look at: ' + ', '.join(bad))
sys.exit(1 if bad else 0)
