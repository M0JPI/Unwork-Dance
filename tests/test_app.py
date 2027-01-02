#!/usr/bin/env python3
"""Presses everything, and checks that nothing breaks and nothing is ever finished.

    python3 tests/test_app.py        prints only what fails, and how it ended
    python3 tests/test_app.py -v     prints every check

It needs Google Chrome and: pip install playwright
"""
import functools, http.server, shutil, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
VERBOSE = '-v' in sys.argv[1:]
bad = []


def check(name, ok, more=''):
    if VERBOSE or not ok:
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
    # the welcome has tests of its own, at the end. Everywhere else it's put away as the page opens, leaving nothing kept
    plain = b.new_context

    def past_the_welcome(**k):
        c = plain(**k)
        c.add_init_script("addEventListener('DOMContentLoaded',()=>{if(!document.getElementById('hello').hidden){document.getElementById('comein').click();document.getElementById('hello').hidden=true;document.activeElement.blur();localStorage.removeItem('unwork-dance:welcomed')}})")
        return c
    b.new_context = past_the_welcome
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
    check('John’s four are where he put them', pg.evaluate("[['movement-choir',10,3],['breathe-as-one',3,3],['angry-feet',0,2],['fingertip-rain',10,1]].every(([i,g,h])=>STEPS.some(s=>s.id===i&&s.gate===g&&s.hue===h))"))
    check('each has one home, and no gate or colour is empty', pg.evaluate("new Set(STEPS.map(s=>s.id)).size===STEPS.length&&Object.keys(M).length===STEPS.length+SENS.length&&[...Array(48)].every((_,i)=>STEPS.some(s=>s.gate===(i>>2)&&s.hue===i%4&&!M[s.id].figs))"))
    look = "((ink,a)=>{const c=document.createElement('canvas');c.width=c.height=120;const x=c.getContext('2d',{willReadFrequently:true});x.fillStyle=ink;x.fillRect(0,0,120,120);x.translate(60,60);x.scale(6,-6);Art.face(x,{head:[0,0],look:{f:[Math.sin(a),0,Math.cos(a)],up:[0,1,0]}},ink,ink);const d=x.getImageData(0,0,120,120).data,b=[1,3,5].map(i=>parseInt(ink.substr(i,2),16));let n=0;for(let i=0;i<d.length;i+=4)n+=Math.abs(d[i]-b[0])+Math.abs(d[i+1]-b[1])+Math.abs(d[i+2]-b[2])>90;return n})"
    seen = pg.evaluate("['#f0c49a','#c98d62','#8d5c3e','#6d4530','#a9d3a2','#c3b2ee'].flatMap(k=>[0,Math.PI/2,-Math.PI/2].map(a=>" + look + "(k,a)))")
    check('a face shows on every skin tone, from the front and both sides', min(seen) > 200, seen)
    check('no smile or eye ring is paler than the skin', pg.evaluate("['#f0c49a','#c98d62','#8d5c3e','#6d4530','#a9d3a2','#c3b2ee'].every(k=>{const c=document.createElement('canvas');c.width=c.height=120;const x=c.getContext('2d',{willReadFrequently:true});x.fillStyle=k;x.fillRect(0,0,120,120);x.translate(60,60);x.scale(6,-6);Art.face(x,{head:[0,0],look:{f:[0,0,1],up:[0,1,0]}},k,k);const d=x.getImageData(0,0,120,120).data,s=i=>d[i]+d[i+1]+d[i+2],b=s(0);let n=0;for(let i=0;i<d.length;i+=4)n+=s(i)>b+40;return n<90})"))
    check('six looks, six heads of hair', pg.evaluate("new Set(Art.LOOKS.map(l=>l[2])).size===6"))
    pg.evaluate("document.getElementById('menu').click()")
    t = pg.evaluate("document.getElementById('sheet').textContent")
    check('yoga, India, Egypt and Arabic scholars are credited', all(w in t for w in ('58 are yoga poses', 'India', 'Egypt', 'Arabic')))
    check('Lord of the Dance names Nataraja', pg.evaluate("STEPS.find(s=>s.id==='lord-of-the-dance')[Object.keys(STEPS[0]).find(k=>typeof STEPS.find(s=>s.id==='lord-of-the-dance')[k]==='string'&&STEPS.find(s=>s.id==='lord-of-the-dance')[k].includes('Nataraja'))]") is not None)
    pg.evaluate("document.getElementById('sheet').close()")
    check('Bee Breath covers the eyes, and nothing else does', pg.evaluate("['bee-breath','mountain'].map(i=>{const b=STEPS.find(s=>s.id===i);return Troupe.pose(b,b.hue,.5,true).every(q=>q.veil===1)})+''") == 'true,false')
    # Magnum Opus: the wheel without the glass, in five orders
    mo = b.new_context(viewport={'width': 360, 'height': 638}, has_touch=True).new_page()
    mo.on('pageerror', lambda e: errors.append(str(e)))
    mo.goto(URL)
    mo.wait_for_timeout(600)
    mo.click('header [data-tab=opus]')
    check('Magnum Opus shows the wheel and not the glass', (mo.wait_for_timeout(1500), mo.is_visible('.leaf.l svg') and mo.is_visible('.leaf.r svg') and not mo.is_visible('#cv') and not mo.is_visible('#breathe'))[1])
    check('every order has all twelve feelings, and a line for each', mo.evaluate("ORDERS.length===5&&ORDERS.every(o=>new Set(o.at).size===12&&o.at.every((f,g)=>FEELS[f]&&PAIRS[g+'-'+f]))&&Object.keys(PAIRS).every(k=>ORDERS.some(o=>k===k.split('-')[0]+'-'+o.at[k.split('-')[0]]))"))
    here = "(s=>document.querySelector('.ogo').getBoundingClientRect().bottom<=innerHeight&&document.getElementById('panel').scrollWidth<=innerWidth&&document.querySelector('#opus h2').textContent.startsWith(GATES[s.gate].name))(Opus.state())"
    seen, colours = [], []
    for o in mo.evaluate('ORDERS.map(o=>o.id)'):
        mo.evaluate('Opus.start()')
        mo.click(f'[data-order={o}]')
        colours.append(mo.evaluate("[...document.querySelectorAll('.leaf.l g[data-gate] path:first-child')].map(p=>p.getAttribute('fill')).sort().join()"))
        mo.click('.ogo .on')
        for g in range(12):
            seen.append(mo.evaluate(here) and mo.evaluate('Opus.state().gate') == g and mo.evaluate('Game.Z.gate') == g)
            mo.click('.ogo .on')
        seen.append('That was the Great Work' in mo.inner_text('#opus'))
    check('all sixty gates can be walked, with the buttons in reach on a 360 by 638 phone', all(seen), seen)
    check('the colours are the same twelve in every order', len(set(colours)) == 1)
    mo.evaluate('Opus.start()')
    at = []
    for i in range(12):
        mo.evaluate(f"document.querySelectorAll('.opick button')[{i}].click()")
        at.append(mo.evaluate("(s=>ORDERS.find(o=>o.id===s.order).at[s.gate])(Opus.state())"))
        mo.click('header [data-tab=opus]')
    check('starting from a feeling goes to its gate, and a second tap on the tab goes back', at == list(range(12)) and mo.evaluate('Opus.state().gate') == -1, at)
    mo.evaluate("document.querySelector('.leaf.r [data-gate=\"8\"] path').dispatchEvent(new MouseEvent('click',{bubbles:true}))")
    mo.keyboard.press('ArrowRight')
    check('the wheel can be tapped, and the arrow keys walk it', mo.evaluate('Opus.state().gate') == 9)
    way = "(s=>STEPS.some(q=>q.gate===s.gate&&q.name===document.querySelector('#oway h3')?.textContent))(Opus.state())"
    check('no movement until it is let go', not mo.evaluate(way))
    mo.click('#opus .olet')
    check('Let go in Opus stays there, at that gate, with a way to dance it', mo.evaluate("App.state().god&&Opus.state().gate===9") and mo.is_visible('#opus') and mo.evaluate(way) and mo.inner_text('#opus .olet') == 'Let Love')
    foot = "(()=>{const p=document.getElementById('panel').getBoundingClientRect(),c=document.getElementById('oway').getBoundingClientRect();return Math.abs(p.bottom-c.bottom-6)<2&&c.top>=p.top&&Math.abs(p.bottom-innerHeight)<2})()"
    check('the whole dance box sits at the foot of a small phone', mo.evaluate(foot))
    mo.click('header [data-tab=play]')
    mo.click('header [data-tab=opus]')
    check('and when Opus is pressed while let go', mo.evaluate(foot))
    mo.wait_for_timeout(1400)
    mo.evaluate('Opus.go(8);Opus.settle()')
    sat = mo.evaluate("[...Array(36)].map(()=>{Game.turn(1);return " + foot + "})")
    check('and stays there as it walks', all(sat), sat)
    ends = []
    for button, tall in (('#full', 780), ('#fsMenu', 638), ('#full', 753), ('#fsMenu', 638)):
        mo.click(button)
        ends.append(mo.evaluate(foot))
        mo.wait_for_timeout(250)
        mo.set_viewport_size({'width': 360, 'height': tall})  # the phone's bars go or come back a moment later
        mo.wait_for_timeout(300)
        ends.append(mo.evaluate(foot) and mo.evaluate("document.body.classList.contains('fs')") == (button == '#full'))
    check('and going to and from full screen, before and after the screen changes size', all(ends), ends)
    fits = '''()=>STEPS.filter(s=>{const c=document.getElementById('oway'),q=c.querySelectorAll('p');c.classList.remove('snug');c.querySelector('h3').textContent=s.name;q[1].textContent=s.text;q[2].textContent=GATES[s.gate].you;Opus.settle();return !(LOW)}).map(s=>s.name)'''
    low = "(()=>{const p=document.getElementById('side').getBoundingClientRect(),c=document.getElementById('oway').getBoundingClientRect();return Math.abs(innerHeight-c.bottom-6)<2&&c.top>=p.top})()"
    turns = []
    for button, tall in ((None, 330), ('#full', 360), ('#fsMenu', 330)):
        if button:
            mo.click(button)
            mo.wait_for_timeout(250)
        mo.set_viewport_size({'width': 780, 'height': tall})
        mo.wait_for_timeout(300)
        turns.append(mo.evaluate(low))
        turns.append(mo.evaluate(fits.replace('LOW', low)) == [])
        mo.evaluate('Game.turn(1)')
        turns.append(mo.evaluate(low))
        mo.click('header [data-tab=play]') if tall == 330 else None
        mo.click('header [data-tab=opus]') if tall == 330 else None
        turns.append(mo.evaluate(low))
    mo.evaluate("App.takeBack()")
    mo.evaluate("Opus.go(4)")
    mo.evaluate("document.querySelector('#opus .olet').click()")
    turns.append(mo.evaluate(low))
    mo.set_viewport_size({'width': 360, 'height': 638})
    mo.wait_for_timeout(300)
    turns.append(mo.evaluate(foot))
    check('and sideways: turned round, in and out of full screen, with every dance, and as Let go or Opus is pressed', all(turns), turns)
    mo.evaluate("document.getElementById('panel').scrollTop=400")
    mo.click('#full')
    mo.wait_for_timeout(300)
    there = mo.evaluate(foot)
    mo.click('#fsMenu')
    mo.wait_for_timeout(300)
    check('even if you had scrolled away', there and mo.evaluate(foot))
    tall = mo.evaluate('''()=>STEPS.filter(s=>{const c=document.getElementById('oway'),q=c.querySelectorAll('p');c.classList.remove('snug');c.querySelector('h3').textContent=s.name;q[1].textContent=s.text;q[2].textContent=GATES[s.gate].you;Opus.settle();return !(''' + foot + ''')}).map(s=>s.name)''')
    check('whichever of the 179 dances it is', not tall, tall)
    mo.evaluate("document.getElementById('panel').scrollTop=0;document.getElementById('panel').scrollTop+=400")
    y = mo.evaluate("document.getElementById('panel').scrollTop")
    mo.evaluate('Game.turn(1)')
    check('but it leaves you be if you have scrolled away to read', y > 300 and abs(mo.evaluate("document.getElementById('panel').scrollTop") - y) < 3, y)
    mo.evaluate('Opus.go(9)')
    mo.evaluate('Game.turn(1)')
    check('and the next gate has its own', mo.evaluate('Opus.state().gate') == 10 and mo.evaluate(way))
    ink = "k=>[...document.querySelectorAll('.leaf.l g[data-gate]')].map(g=>g.querySelectorAll('path[stroke]')[k].getAttribute('fill'))"
    page = mo.evaluate("ORDERS.find(o=>o.id===Opus.state().order).at.map(f=>FEELS[f][2])")
    rings = []
    for g in mo.evaluate('GLAMS.map(g=>g.id)'):
        mo.evaluate(f"Game.Z.glam='{g}';Opus.show()")
        rings.append(mo.evaluate(ink, 1)[0])
        check(f'let go, the gates take {g}, and the feelings keep the colours of the page', mo.evaluate("(r=>r===`rgb(${GLAMS.find(g=>g.id===Game.Z.glam).ring})`)(" + repr(rings[-1]) + ")") and mo.evaluate(ink, 0) == page)
    check('each glamour has its own ring', len(set(rings)) == 6, rings)
    mo.evaluate('Opus.go(9)')
    mo.click('#opus .olet')
    check('back in control, the gates are as on the page', mo.evaluate(ink, 1)[0] == '#1a1348' and mo.evaluate(ink, 0) == page)
    check('the same button takes it back', mo.evaluate("!App.state().god&&Opus.state().gate===9") and mo.inner_text('#opus .olet') == 'Let go')
    mo.click('header [data-tab=cabinet]')
    mo.click('#let')
    kept = mo.evaluate("App.state().god") and mo.is_visible('#cabinet') and mo.inner_text('#let') == 'Let Love'
    mo.click('#let')
    check('the Cabinet has the same button, and it stays there too', kept and not mo.evaluate('App.state().god') and mo.is_visible('#cabinet') and mo.inner_text('#let') == 'Let go')
    mo.click('header [data-tab=opus]')
    mo.wait_for_timeout(1400)
    for k, name in enumerate(('Fight', 'Flight', 'Freeze', 'Flock')):
        mo.evaluate(f"document.querySelector('.leaf.r [data-resp=\"{k}\"] path').dispatchEvent(new MouseEvent('click',{{bubbles:true}}))")
        t = mo.inner_text('#opus')
        check(f'{name} opens, with things to try and its three feelings', t.count(name) > 0 and 'Things to try' in t and len(mo.query_selector_all('.opick button')) == 3 and mo.evaluate('Opus.state().view') == k and mo.evaluate("document.querySelector('.ogo').getBoundingClientRect().bottom<=innerHeight"))
    mo.click('.ogo [data-more="-1"]')
    check('and goes back to the gate it came from', mo.evaluate('Opus.state().gate') == 9)
    mo.click('#opus [data-ring]')
    got = mo.evaluate("[...document.querySelectorAll('#ring a')].map(a=>a.getAttribute('href'))")
    check('People To Ring opens, with four websites, and no number is a link', mo.evaluate("document.getElementById('ring').open") and got == ['https://www.samaritans.org/', 'https://www.galop.org.uk/', 'https://giveusashout.org/', 'https://www.nhs.uk/nhs-services/mental-health-services/'] and mo.evaluate("[...document.querySelectorAll('#ring a')].every(a=>!/[0-9]/.test(a.textContent))"), got)
    check('the NHS box has 111 and 999', mo.evaluate("(t=>t.includes('111')&&t.includes('999'))(document.querySelector('#ring .ring div:last-child').textContent)"))
    mo.click('#shut')
    mo.keyboard.press('o')
    n = mo.evaluate('Game.drawn()')
    mo.wait_for_timeout(700)
    check('nothing is drawn behind it', mo.evaluate('Game.drawn()') == n)
    mo.evaluate('Opus.go(12)')
    o0 = mo.evaluate('Opus.state().order')
    mo.click('#opus .olet')
    check('after the twelfth, Let go sets off again in the next order', mo.evaluate('Opus.state().gate===0&&App.state().god') and mo.evaluate('Opus.state().order') != o0)
    mo.click('header [data-tab=play]')
    mo.wait_for_timeout(1700)
    check('and Play shows the glass, still let go', mo.evaluate('App.state().god') and mo.is_visible('#cv') and not mo.is_visible('#opus') and mo.evaluate('Game.drawn()') > n)
    mo.click('header [data-tab=opus]')
    check('Breathe waits for the doors', mo.evaluate("document.body.classList.contains('moving')") and not mo.is_visible('#breathe'))
    at = mo.evaluate('Game.Z.gate')
    check('Opus keeps what has been let go, at the gate being danced', mo.is_visible('#opus') and not mo.is_visible('#given') and mo.evaluate('App.state().god') and mo.evaluate('Opus.state().gate') == at and 'walking by itself' in mo.inner_text('#opus'))
    mo.click('header [data-tab=opus]')
    check('and a second tap leaves it walking', mo.evaluate('App.state().god') and mo.evaluate('Opus.state().gate') == at)
    o0 = mo.evaluate('Opus.state().order')
    trail = mo.evaluate("[...Array(24)].map(()=>{Game.turn(1);return Opus.state().gate})")
    check('it walks by itself, a gate at a time, and changes the order after the twelfth', trail == [(at + 1 + i) % 12 for i in range(24)] and mo.evaluate('Opus.state().order') != o0 and mo.evaluate('Game.Z.gate===Opus.state().gate'), trail)
    mo.wait_for_timeout(1400)
    mo.evaluate("document.querySelector('.leaf.r [data-value] circle').dispatchEvent(new MouseEvent('click',{bubbles:true}))")
    hid = mo.is_visible('#breathe')
    mo.wait_for_timeout(1500)
    check('Value opens the doors on Play, still let go, and Breathe comes once they are still', mo.evaluate("document.body.dataset.tab==='play'&&App.state().god") and mo.is_visible('#given') and mo.is_visible('#step') and not hid and mo.is_visible('#breathe'))
    mo.click('header [data-tab=opus]')
    g = mo.evaluate('Opus.state().gate')
    mo.click('#opus .ogo .on')
    check('a button in Opus takes hold again, and does its own job', not mo.evaluate('App.state().god') and mo.is_visible('#opus') and mo.evaluate('Opus.state().gate') == g + 1 and mo.inner_text('#opus .olet') == 'Let go', g)
    mo.evaluate("App.letGo()")
    mo.click('header [data-tab=opus]')
    mo.click('#opus .olet')
    check('Let Love takes it back and does only that', not mo.evaluate('App.state().god') and mo.is_visible('#opus') and mo.evaluate('Opus.state().gate>=0'))
    mo.evaluate("App.letGo()")
    mo.click('header [data-tab=opus]')
    mo.evaluate("document.querySelector('#opus [data-ring]').click();document.getElementById('sheet').close()")
    check('People To Ring leaves it let go', mo.evaluate('App.state().god'))
    kept = []
    for t, s in (('cabinet', '#cabinet'), ('play', '#given'), ('opus', '#opus'), ('cabinet', '#cabinet')):
        mo.click(f'header [data-tab={t}]')
        mo.wait_for_timeout(1400)
        kept.append(mo.evaluate('App.state().god') and [q for q in ('#play', '#cabinet', '#opus', '#given') if mo.is_visible(q)] == [s])
    check('none of the three buttons changes what has been let go, and each shows its own page', all(kept), kept)
    mo.evaluate("document.getElementById('panel').scrollTop=150")
    mo.evaluate("(b=>b.click())(document.querySelector('[data-lever=foxfire]'))")
    check('a lever in the Cabinet takes hold again, does its job and stays put', mo.evaluate("!App.state().god&&Game.on('foxfire')&&document.getElementById('panel').scrollTop===150") and mo.is_visible('#cabinet'))
    mo.click('header [data-tab=play]')
    check('and Play is Play again', mo.is_visible('#play') and not mo.is_visible('#given') and mo.is_visible('#step'))
    for w in ('play', 'cabinet', 'opus'):
        mo.click(f'header [data-tab={w}]')
    check('and when not let go, they never let go', not mo.evaluate('App.state().god'))
    mo.click('header [data-tab=opus]')
    mo.wait_for_timeout(1400)
    mo.click('header [data-tab=cabinet]')
    check('the doors swing, and are out of the way once open', (mo.is_visible('.leaf.l'), mo.wait_for_timeout(1600), mo.is_visible('.leaf.l'))[::2] == (True, False))
    check('the Cabinet still has its glass', mo.is_visible('#cv') and mo.is_visible('#cabinet') and not mo.is_visible('#opus'))
    mo.close()
    for w in (753, 780):
        mo = b.new_context(viewport={'width': w, 'height': 360}).new_page()
        mo.goto(URL)
        mo.wait_for_timeout(500)
        mo.click('#full')
        mo.click('#cap')
        mo.wait_for_timeout(300)
        for shown in ('false', 'true'):
            mo.evaluate(f'App.showLaban({shown})')
            q = mo.evaluate('''()=>{const e=document.getElementById('fsBox');let least=99;const bad=STEPS.filter(s=>{App.boxText('fs',s,STAGES[s.hue].how);least=Math.min(least,parseFloat(e.style.fontSize));return e.scrollHeight>e.clientHeight}).map(s=>s.name),G=Game.size();return[bad,least,e.getBoundingClientRect().left>=G.cx+G.R,G.R]}''')
            check(f'sideways in full screen at {w}, the dance box has large words, all of each dance, and room for the wheel (Laban {shown})', not q[0] and q[1] >= 16 and q[2] and q[3] > 170, q)
        mo.close()
    sp = b.new_context().new_page()
    sp.goto(URL)
    sp.wait_for_timeout(600)
    st = [sp.evaluate('Sound.state()')]
    for v, w in (('true', 700), ('false', 3200), ('true', 700)):
        sp.evaluate(f'Sound.set({v})')
        sp.wait_for_timeout(w)
        st.append(sp.evaluate('Sound.state()'))
    sp.evaluate("Object.defineProperty(document,'hidden',{get:()=>true,configurable:true});document.dispatchEvent(new Event('visibilitychange'))")
    sp.wait_for_timeout(3200)
    st.append(sp.evaluate('Sound.state()'))
    sp.evaluate("delete document.hidden;document.dispatchEvent(new Event('visibilitychange'))")
    sp.wait_for_timeout(500)
    st.append(sp.evaluate('Sound.state()'))
    check('sound holds the audio only while it is on and in sight', st == ['none', 'running', 'suspended', 'running', 'suspended', 'running'], st)
    def rate():
        n = sp.evaluate('Game.drawn()')
        sp.wait_for_timeout(3000)
        return (sp.evaluate('Game.drawn()') - n) / 3
    sp.evaluate("document.hasFocus=()=>true")
    r1 = rate()
    sp.evaluate("document.hasFocus=()=>false")
    r2 = rate()
    if VERBOSE:
        print(f'     {r1:.0f} pictures a second in use, {r2:.0f} beside another window')
    check('it leaves room for other apps, and keeps its pace beside another window', 8 < r2 <= 31.5 and 8 < r1 <= 31.5, (r1, r2))
    sp.close()
    check('and is hidden from behind', pg.evaluate(look + "('#6d4530',Math.PI)") == 0)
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
    pg.evaluate("Game.gate(11);Game.opened(Game.STAY-.0001)")
    pg.wait_for_timeout(900)
    check('after its stay the next gate opens', pg.evaluate('Game.Z.gate===0'))
    pg.evaluate("Game.Z.course=.9999;Game.opened(0)")
    pg.wait_for_timeout(900)
    check('the colours go round on their own', pg.evaluate('Game.Z.gate===0&&Game.stage()===0'))
    pg.evaluate("Game.gate(7);Game.Z.course=.6")
    pg.evaluate("document.getElementById('again').click()")
    check('Begin again goes to Calcination and Nigredo', pg.evaluate("Game.Z.gate===0&&Game.stage()===0&&Game.Z.course<.01&&Math.abs(Game.opened())<.01") and pg.inner_text('#gn') == 'Calcination')
    pg.evaluate("App.letGo()")
    pg.wait_for_timeout(300)
    pg.evaluate("App.takeBack();document.getElementById('again').click()")
    walk = pg.evaluate('''()=>{const L=[],see=()=>L.push([Game.Z.gate,Game.stage(),Game.Z.course,Game.opened()]);see();
        for(let i=0;i<48;i++){document.getElementById('next').click();see()}for(let i=0;i<48;i++){document.getElementById('prev').click();see()}return L}''')
    want = [(i % 12, (i * 3 // 4) % 4) for i in list(range(49)) + list(range(47, -1, -1))]
    check('the arrows keep the four trips, there and back', [tuple(q[:2]) for q in walk] == want and all(abs(q[2] - (k * 3 / 16) % 1) < .02 for q, k in zip(walk, list(range(49)) + list(range(47, -1, -1)))), walk[:6])
    check('every pair of gate and colour starts once in the trips it should', len({tuple(q[:2]) for q in walk[:48]}) == 48)
    pg.evaluate("Game.gate(3);Game.Z.course=.3;document.getElementById('next').click()")
    g = pg.evaluate("[Game.Z.gate,(Game.Z.course-4*3/16)*4]")
    check('and find the nearest trip after a gate is chosen', g[0] == 4 and abs(g[1] - round(g[1])) < .02, g)
    pg.evaluate("document.getElementById('again').click();App.letGo()")
    pg.wait_for_timeout(300)
    check('and Let go carries on from there', pg.evaluate("Game.Z.gate===0&&Game.stage()===0&&Game.opened()<.02"))
    pg.evaluate("App.takeBack()")
    pg.evaluate("Game.gate(5)")
    check('a gate you choose stays longer', pg.evaluate('Game.opened()<-.3'))
    # step through it as the game does: every gate meets every colour, about equally, in four times round the wheel
    met = {}
    for k in range(9 * 64):
        g, c = int(k / 64 / (3 / 16)) % 12, int(k / 64 * 4) % 4
        met[g, c] = met.get((g, c), 0) + 1
    check('every gate meets all four colours', len(met) == 48 and pg.evaluate('Game.STAY') == 3 / 16, min(met.values()))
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
    pg.wait_for_timeout(300)
    check('Breathe has a middle size in control', pg.evaluate("(p=>{p.scrollTop=0;const c=document.getElementById('step').getBoundingClientRect();return !Game.size().round&&document.getElementById('stage').clientHeight>innerHeight*.3&&c.bottom<=innerHeight})(document.getElementById('panel'))"))
    n0 = len(errors)
    pg.evaluate('Game.Z.dial.focus=.5')
    pg.wait_for_timeout(300)
    check('and the focus dial works in it', len(errors) == n0, errors[-2:])
    pg.evaluate('Game.Z.dial.focus=0')
    pg.click('#breathe')
    pg.wait_for_timeout(400)
    check('Breathe makes room for all the words about the dance', pg.evaluate("(p=>{p.scrollTop=0;return document.getElementById('step').getBoundingClientRect().bottom<=innerHeight&&document.getElementById('stage').clientHeight===104})(document.getElementById('panel'))"))
    pg.click('#breathe')
    pg.wait_for_timeout(400)
    check('and gives the wheel back', pg.evaluate("Game.size().round===true"))
    check('the sum is not cut off', pg.evaluate("(e=>e.scrollWidth<=e.clientWidth)(document.getElementById('foot'))"))
    pg.click('#let')
    pg.wait_for_timeout(600)
    check('it wears a glamour of its own choosing', pg.evaluate("(()=>{const b=document.getElementById('let'),seen=new Set;let ok=true;for(let i=0;i<40;i++){App.takeBack(false);const was=Game.Z.glam;App.letGo();const a=GLAMS.find(g=>g.id===Game.Z.glam).accent,n=parseInt(a.slice(1),16);seen.add(a);ok=ok&&Game.Z.glam!==was&&getComputedStyle(b).backgroundColor===`rgb(${n>>16}, ${n>>8&255}, ${n&255})`}return ok&&seen.size===GLAMS.length})()"))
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
    check('taking control keeps the middle size', pg.evaluate("Game.size().round===false&&document.body.classList.contains('mid')") and pg.is_visible('#step'))
    pg.click('header [data-tab=cabinet]')
    pg.wait_for_timeout(200)
    h1 = pg.evaluate("document.getElementById('stage').clientHeight")
    pg.click('#breathe')
    pg.wait_for_timeout(200)
    h2 = pg.evaluate("document.getElementById('stage').clientHeight")
    pg.click('#breathe')
    pg.wait_for_timeout(200)
    h3 = pg.evaluate("document.getElementById('stage').clientHeight")
    round3 = pg.evaluate('Game.size().round')
    pg.click('#breathe')
    pg.click('header [data-tab=play]')
    pg.wait_for_timeout(200)
    check('Breathe has the same three sizes in the Cabinet', h1 > 200 and h2 == 104 and h3 > 300 and round3 and pg.evaluate("document.body.classList.contains('mid')"), (h1, h2, h3))
    pg.evaluate("Game.Z.who.faerie=false;Game.Z.on.partner=false")
    pg.click('#let')
    r = pg.evaluate("(()=>{let off=0,run=0,most=0,fold=0;for(let i=0;i<1500;i++){App.given();if(!Game.Z.who.faerie){off++;most=Math.max(most,++run)}else run=0;if(Game.Z.folds>1)fold++}return[Game.on('partner'),off/1500,most,fold/1500]})()")
    check('in Let go both faeries stay, and are only rarely away', r[0] and 0 < r[1] < .06 and r[2] == 1 and r[3] < .06, r)
    r = pg.evaluate("(()=>{const seen=[];for(let i=0;i<72;i++){App.given();if(i%3===2)seen.push(Game.Z.world)}return[new Set(seen).size,seen.every((w,i)=>!i||w!==seen[i-1])]})()")
    check('the scene changes every third time, through all twelve', r == [12, True], r)
    pg.click('#let')
    check('and they are there when you take it back', pg.evaluate('!!Game.Z.who.faerie'))
    pg.wait_for_timeout(200)
    pg.click('#breathe')
    pg.click('#breathe')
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
    # full screen: the words under the wheel show and hide the dance box, and nothing covers anything
    for w, h in ((360, 780), (412, 915), (1366, 768), (780, 360)):
        fp = b.new_context(viewport={'width': w, 'height': h}).new_page()
        fp.goto(URL)
        fp.wait_for_timeout(700)
        fp.click('#let')
        fp.click('#full')
        fp.wait_for_timeout(400)
        off = []
        for full in (0, 1):
            fp.evaluate(f'Game.Z.full={"true" if full else "false"};Game.redraw()')
            fp.wait_for_timeout(200)
            a0 = fp.evaluate('[Game.size().cx,Game.size().cy,Game.size().R]')
            fp.click('#cap')
            fp.wait_for_timeout(250)
            for n in range(12):
                fp.evaluate('Game.turn(1)')
                fp.wait_for_timeout(60)
                q = fp.evaluate("(()=>{const G=Game.size(),r=i=>document.getElementById(i).getBoundingClientRect(),B=r('fsBox'),C=r('cap'),O=r('open'),X=r('fsMenu'),hit=(a,b)=>a.left<b.right-1&&b.left<a.right-1&&a.top<b.bottom-1&&b.top<a.bottom-1;return{vis:B.height>40,name:document.getElementById('capt').textContent==='Dancing now'&&document.getElementById('mapL').textContent==='Dancing: '+document.getElementById('fsn').textContent,cover:hit(B,C)||hit(B,O)||hit(B,X),wheel:document.body.classList.contains('land')?G.cx+G.R>B.left+1:G.cy+G.R>B.top+14,cut:B.top<0||B.bottom>innerHeight,cap:document.body.classList.contains('land')&&!G.wide&&Math.hypot(C.left-G.cx,Math.max(0,C.top-G.cy))<G.R-2,god:App.state().god}})()")
                if not q['vis'] or not q['name'] or q['cover'] or q['wheel'] or q['cut'] or q['cap'] or not q['god']:
                    off.append((full, n, q))
            fp.click('#cap' if full else '#fsBox')
            fp.wait_for_timeout(250)
            if fp.is_visible('#fsBox') or fp.evaluate('[Game.size().cx,Game.size().cy,Game.size().R]') != a0:
                off.append((full, 'did not go back'))
        check(f'the dance box shows and hides in full screen at {w} by {h}', not off, off[:2])
        fp.close()
    # Laban's efforts: a choice in the menu that Let go, Begin again and opening the app leave alone, and that fits. Reload the app puts it back to hidden
    check('every movement has a Laban effort', pg.evaluate("STEPS.every(s=>/^(-|[fgdkpwsu]+)$/.test(LABAN[s.id]))&&Object.keys(LABAN).length===STEPS.length+SENS.length"))
    for w, h in ((360, 753), (412, 915), (780, 360), (1366, 768)):
        c2 = b.new_context(viewport={'width': w, 'height': h})
        fp = c2.new_page()
        fp.goto(URL)
        fp.wait_for_timeout(700)
        seen = lambda i: fp.evaluate(f"document.getElementById('{i}').textContent")
        put = lambda v: (fp.click('#menu'), fp.click(f'[data-laban="{v}"]'), fp.click('#shut'))
        got = [seen('mvl') == '' and seen('fsl') == '']
        fp.click('#menu')
        if h > w:
            fp.set_viewport_size({'width': 360, 'height': 638})
            fp.wait_for_timeout(200)
            check('the Laban buttons show in the menu before any scrolling', fp.evaluate("(()=>{const s=document.getElementById('sheet'),b=document.querySelector('[data-laban=\"1\"]').getBoundingClientRect(),d=s.getBoundingClientRect();return s.scrollTop===0&&b.bottom<d.bottom-8})()"))
            fp.set_viewport_size({'width': w, 'height': h})
        fp.click('#shut')
        put('1')
        got.append(seen('mvl').startswith('Laban: ') and seen('mvl') == seen('fsl'))
        fp.click('#let')
        got.append(seen('mvl') != '')
        put('')
        got += [seen('mvl') == '', fp.evaluate('App.state().god')]
        put('1')
        got += [seen('mvl') != '', fp.evaluate('App.state().god')]
        fp.wait_for_timeout(500)
        fp.click('#let')
        got.append(seen('mvl') != '')
        fp.click('#again')
        got += [seen('mvl') != '', fp.evaluate("document.body.classList.contains('laban')")]
        fp.click('#menu')
        got.append(fp.get_attribute('[data-laban="1"]', 'aria-pressed') == 'true')
        fp.click('#shut')
        fp.reload()
        fp.wait_for_timeout(700)
        got.append(seen('mvl') != '')
        with fp.expect_navigation():
            fp.evaluate("document.getElementById('menu').click();document.getElementById('reload').click()")
        fp.wait_for_timeout(700)
        got += [seen('mvl') == '', fp.evaluate("localStorage.getItem('unwork-dance:laban')") is None]
        fp.click('#full')
        fp.click('#cap')
        fp.wait_for_timeout(300)
        r0 = fp.evaluate('Game.size().R')
        fp.evaluate('App.showLaban(true)')
        fp.wait_for_timeout(300)
        r1 = fp.evaluate('Game.size().R')
        over = fp.evaluate("(()=>{const c=document.getElementById('fsBox');return STEPS.filter(s=>{App.boxText('fs',s,STAGES[s.hue].how);const r=c.getBoundingClientRect();return c.scrollHeight>c.clientHeight+1||r.top<0||!document.body.classList.contains('land')&&r.top<Game.size().cy+Game.size().R}).map(s=>s.id)})()")
        check(f'Laban shows, hides, survives Let go, Begin again and reopening, and is hidden again by Reload the app at {w} by {h}', all(got), got)
        check(f'Laban fits in full screen at {w} by {h}', not over and r1 > r0 * .97, (over, r0, r1))
        c2.close()
    # and in the dance box in Opus, where every dance still fits a phone, with the small dancer or not
    for w, h in ((360, 638), (360, 753), (780, 330), (1366, 768)):
        for small in (False, True):
            c2 = b.new_context(viewport={'width': w, 'height': h})
            fp = c2.new_page()
            fp.goto(URL)
            if small:
                fp.evaluate("localStorage.setItem('unwork-dance:dancer-opus','shown')")
                fp.reload()
            fp.wait_for_timeout(700)
            fp.click('header [data-tab=opus]')
            fp.wait_for_timeout(1500)
            fp.evaluate('Opus.go(3)')
            fp.click('#opus .olet')
            line = "document.querySelector('#oway .lab')?.textContent||''"
            put = lambda v: (fp.click('#menu'), fp.click(f'[data-laban="{v}"]'), fp.click('#shut'))
            name = fp.inner_text('#oway h3')
            got = [fp.evaluate(line) == '']
            put('1')
            got += [fp.evaluate(line).startswith('Laban: '), fp.evaluate("(l=>l===App.labanText(STEPS.find(s=>s.name===document.querySelector('#oway h3').textContent)).replace(/<[^>]*>/g,''))(" + line + ")"), fp.inner_text('#oway h3') == name, fp.evaluate('App.state().god')]
            if w < 1000:
                got.append(fp.evaluate('''()=>STEPS.filter(s=>{const c=document.getElementById('oway'),q=c.querySelectorAll('p');c.querySelector('h3').textContent=s.name;q[1].textContent=s.text;q[2].innerHTML=App.labanText(s);q[3].textContent=GATES[s.gate].you;Opus.settle();const r=c.getBoundingClientRect(),p=document.getElementById(innerWidth>600?'side':'panel').getBoundingClientRect();return Math.abs(p.bottom-r.bottom-6)>2||r.top<p.top||c.scrollWidth>c.clientWidth}).map(s=>s.name)''') == [])
            fp.evaluate('Game.turn(1)')
            got.append(fp.evaluate(line) != '')
            put('')
            got.append(fp.evaluate(line) == '')
            check(f'Laban shows and hides in the Opus dance box, and fits, at {w} by {h}' + (' with the small dancer' if small else ''), all(got), got)
            c2.close()
    # a veil covers the app while it loads and as it wakes, and never stays
    c2 = b.new_context(viewport={'width': 360, 'height': 638})
    fp = c2.new_page()
    broke = []
    fp.on('pageerror', lambda e: broke.append(str(e)))
    fp.add_init_script("""window.seen=[];(function f(){const d=document.getElementById('dusk');if(d)seen.push([+getComputedStyle(d).opacity,typeof Game==="undefined"?0:Game.drawn()]);requestAnimationFrame(f)})();
      window.hide=v=>{for(const[k,x]of[['hidden',v],['visibilityState',v?'hidden':'visible']])Object.defineProperty(document,k,{get:()=>x,configurable:true});document.dispatchEvent(new Event('visibilitychange'))}""")
    fp.goto(URL)
    fp.wait_for_timeout(2500)
    veil = "+getComputedStyle(document.getElementById('dusk')).opacity"
    got = [('covers the loading', fp.evaluate('seen.length>5&&seen.every(([o,n])=>o===1||n>2)')), ('lifts', fp.evaluate(veil) == 0)]
    got.append(('and is out of the way', fp.evaluate("document.elementFromPoint(40,24).closest('[data-tab]')!=null")))
    fp.evaluate('hide(true)')
    got.append(('falls out of sight', fp.evaluate(veil) == 1))
    fp.wait_for_timeout(2300)
    fp.evaluate("hide(false);window.n0=Game.drawn();seen.length=0")
    fp.wait_for_timeout(100)
    got.append(('covers the waking', fp.evaluate(veil) == 1))
    fp.wait_for_timeout(1600)
    got.append(('until it has drawn again', fp.evaluate('seen.every(([o,n])=>o===1||n>n0+2)') and fp.evaluate(veil) == 0))
    fp.evaluate('hide(true)')
    fp.wait_for_timeout(2300)
    fp.evaluate("hide(false);window.k=setInterval(()=>document.getElementById('cv').dispatchEvent(new Event('contextlost')),100)")
    fp.wait_for_timeout(1500)
    got.append(('waits while pictures are being given back', fp.evaluate(veil) == 1))
    fp.wait_for_timeout(2600)
    got.append(('but not for ever', fp.evaluate(veil) == 0))
    fp.evaluate('clearInterval(k);hide(true);hide(false)')
    fp.wait_for_timeout(700)
    got.append(('a glance away is no matter', fp.evaluate(veil) == 0))
    fp.click('header [data-tab=opus]')
    fp.wait_for_timeout(1500)
    fp.evaluate('hide(true)')
    fp.wait_for_timeout(2300)
    fp.evaluate('hide(false)')
    fp.wait_for_timeout(1500)
    got.append(('in Opus too', fp.evaluate(veil) == 0))
    c2.close()
    c2 = b.new_context(viewport={'width': 360, 'height': 638})
    fq = c2.new_page()
    fq.route('**/app.js', lambda r: r.abort())
    fq.goto(URL)
    fq.wait_for_timeout(8200)
    got.append(('lifts by itself if the app never starts', fq.evaluate(veil) == 0))
    check('a veil covers the app as it loads and wakes, and always lifts', all(g[-1] for g in got) and not broke, (got, broke))
    c2.close()
    # the dance box in full screen is kept as it was left, until Reload the app
    for w, h in ((360, 753), (1366, 768)):
        c2 = b.new_context(viewport={'width': w, 'height': h})
        fp = c2.new_page()
        broke = []
        fp.on('pageerror', lambda e: broke.append(str(e)))

        def opened():
            fp.wait_for_timeout(900)
            plain = fp.is_visible('#fsBox')
            fp.click('#full')
            fp.wait_for_timeout(500)
            return not plain and fp.is_visible('#fsBox') and fp.get_attribute('#cap', 'aria-expanded') == 'true'

        fp.goto(URL)
        got = [not opened()]
        fp.click('#cap')
        fp.reload()
        got.append(opened())
        fp.click('#fsBox')
        fp.reload()
        got.append(not opened())
        fp.click('#cap')
        fp.click('#fsMenu')
        fp.click('#again')
        fp.reload()
        got.append(opened())
        fp.click('#fsMenu')
        fp.click('#menu')
        fp.evaluate("window.old=1;document.getElementById('reload').click()")
        fp.wait_for_function('window.old===undefined')
        got += [not opened(), fp.evaluate("localStorage.getItem('unwork-dance:box')") is None]
        check(f'the dance box in full screen is kept as it was left, and Reload the app puts it away, at {w} by {h}', all(got) and not broke, (got, broke))
        c2.close()
    # each time round the wheel, the next order of feelings: let go, in Opus or out of it, and with Go round again
    c2 = b.new_context(viewport={'width': 360, 'height': 753})
    fp = c2.new_page()
    fp.goto(URL)
    fp.wait_for_timeout(1200)
    five = fp.evaluate('ORDERS.map(o=>o.id)')
    order = lambda: fp.evaluate('Opus.state().order')
    got = []
    fp.evaluate('App.letGo()')
    for k, tab in enumerate(('opus', 'play', 'cabinet', 'opus', 'opus')):
        fp.evaluate("document.querySelector('header [data-tab=opus]').click()")
        fp.wait_for_timeout(1500)
        got.append((k, 'this order all the way round', order() == five[k % 5]))
        fp.evaluate('()=>{let n=0;while(Game.Z.gate!==11&&n++<9e4)Game.tick(.1)}')
        got.append((k, 'up to the twelfth', order() == five[k % 5] and fp.evaluate('Opus.state().gate') == 11))
        fp.evaluate(f"document.querySelector('header [data-tab={tab}]').click()")
        fp.wait_for_timeout(1500)
        fp.evaluate('()=>{let n=0;while(Game.Z.gate===11&&n++<9e4)Game.tick(.1)}')
        fp.evaluate("document.querySelector('header [data-tab=opus]').click()")
        fp.wait_for_timeout(1500)
        got.append((k, tab, 'then the next', order() == five[(k + 1) % 5] and fp.get_attribute(f'[data-order={five[(k + 1) % 5]}]', 'aria-pressed') == 'true'))
    fp.evaluate('App.takeBack();Opus.start()')
    for k in range(5):
        for _ in range(13):
            fp.click('#opus .ogo .on')
        got.append((k, 'in control, after the twelfth', order() == five[k] and fp.evaluate('Opus.state().gate') == 12))
        fp.click('#opus [data-step="-1"]')
        fp.click('#opus .ogo .on')
        got.append((k, 'back and on again changes nothing', order() == five[k]))
        fp.click('#opus .ogo .on')
        got.append((k, 'Go round again', order() == five[(k + 1) % 5] and fp.evaluate('Opus.state().gate') == 0))
        fp.evaluate('Opus.start()')
    check('each time round the wheel comes the next order, in control and let go, whichever pane it ends in', all(g[-1] for g in got), [g for g in got if not g[-1]])
    c2.close()
    # the small dancer's picture is always the size of its place, which changes with the dance, so it's never cut off or stretched
    for w, h in ((360, 638), (360, 700), (780, 330), (1366, 664)):
        c2 = b.new_context(viewport={'width': w, 'height': h})
        fp = c2.new_page()
        fp.goto(URL)
        fp.evaluate("localStorage.setItem('unwork-dance:dancer-opus','shown')")
        fp.reload()
        fp.wait_for_timeout(1200)
        fp.evaluate("App.letGo();document.querySelector('header [data-tab=opus]').click()")
        fp.wait_for_timeout(1600)
        got = []
        for _ in range(14):
            fp.evaluate('()=>{const n=Troupe.now();let i=0;while(Troupe.now()===n&&i++<900)Game.tick(.1)}')
            fp.wait_for_timeout(130)
            got.append(fp.evaluate("(()=>{const c=document.getElementById('ofae'),d=Math.min(2,devicePixelRatio);return[c.width,Math.round(c.clientWidth*d),c.height,Math.round(c.clientHeight*d)]})()"))
        check(f'the small dancer in Opus fits its place as the dances change, at {w} by {h}', all(q[0] == q[1] and q[2] == q[3] for q in got), got)
        c2.close()
    # opened at the twelfth gate, its first time round counts as well. There, let go, the second movement brings Go round again
    c2 = b.new_context(viewport={'width': 360, 'height': 753})
    fp = c2.new_page()
    broke = []
    fp.on('pageerror', lambda e: broke.append(str(e)))
    fp.add_init_script("const R=Math.random;Math.random=()=>.97;addEventListener('load',()=>Math.random=R)")  # so it opens there
    fp.goto(URL)
    fp.wait_for_timeout(1200)
    got = [('it opens at the twelfth', fp.evaluate('Game.Z.gate') == 11)]
    fp.evaluate("App.letGo();document.querySelector('header [data-tab=opus]').click()")
    fp.wait_for_timeout(1500)
    fp.evaluate('()=>{let n=0;while(Game.Z.gate===11&&n++<9e4)Game.tick(.1)}')
    got.append(('and the next order follows', fp.evaluate('[Opus.state().order,ORDERS[1].id]') == [fp.evaluate('ORDERS[1].id')] * 2))
    label = lambda: fp.inner_text('#opus .ogo .on')
    another = '()=>{const n=Troupe.now();let i=0;while(Troupe.now()===n&&i++<900)Game.tick(.1)}'
    for lap in range(3):
        fp.evaluate('()=>{let n=0;while(Game.Z.gate!==10&&n++<9e4)Game.tick(.1)}')
        fp.evaluate(another)
        got.append((lap, 'the eleventh', label() in ('Next gate', 'And then?') if fp.evaluate('Game.Z.gate') == 11 else label() == 'Next gate'))
        fp.evaluate('()=>{let n=0;while(Game.Z.gate!==11&&n++<9e4)Game.tick(.1)}')
        got.append((lap, 'the first movement', label() == 'And then?'))
        fp.evaluate(another)
        got.append((lap, 'the second', fp.evaluate('Game.Z.gate') == 11 and label() == 'Go round again'))
        if lap == 0:
            fp.evaluate("document.querySelector('header [data-tab=play]').click()")
            fp.wait_for_timeout(1500)
            fp.evaluate("document.querySelector('header [data-tab=opus]').click()")
            fp.wait_for_timeout(1500)
            got.append((lap, 'and there and back', label() == 'Go round again' or fp.evaluate('Game.Z.gate') != 11))
            fp.evaluate('()=>{let n=0;while(Game.Z.gate===11&&n++<9e4)Game.tick(.1)}')
            got.append((lap, 'then Next gate', label() == 'Next gate'))
        if lap == 1:
            o = fp.evaluate('ORDERS.findIndex(o=>o.id===Opus.state().order)')
            fp.click('#opus .ogo .on')
            got.append((lap, 'pressed', fp.evaluate('[Opus.state().gate,Game.Z.gate,ORDERS.findIndex(o=>o.id===Opus.state().order),App.state().god]') == [0, 0, (o + 1) % 5, False]))
            fp.evaluate('Opus.go(11)')
            fp.evaluate('for(let i=0;i<900;i++)Game.tick(.1)')
            got.append((lap, 'in control, as before', label() == 'And then?'))
            fp.click('#opus .ogo .on')
            got.append((lap, 'with its page', fp.evaluate('Opus.state().gate') == 12 and label() == 'Go round again'))
            fp.evaluate('Opus.go(11)')
            fp.click('#opus .olet')
            got.append((lap, 'let go there', label() == 'And then?'))
            fp.evaluate('()=>{const n=Troupe.now();let i=0;while(Troupe.now()===n&&i++<900)Game.tick(.1)}')
            got.append((lap, 'and the one after', label() == 'Go round again'))
            fp.evaluate('()=>{let n=0;while(Game.Z.gate===11&&n++<9e4)Game.tick(.1)}')
        if lap == 2:
            fp.evaluate('App.takeBack()')
            got.append((lap, 'taken back', label() == 'And then?'))
    check('let go at the twelfth gate, the second movement brings Go round again, and in control nothing changes', all(g[-1] for g in got) and not broke, ([g for g in got if not g[-1]], broke))
    c2.close()
    # let go at the twelfth gate, taking hold again leads to its page once Go round again has come, and not before
    c2 = b.new_context(viewport={'width': 360, 'height': 753})
    fp = c2.new_page()
    broke = []
    fp.on('pageerror', lambda e: broke.append(str(e)))
    fp.goto(URL)
    fp.wait_for_timeout(1200)
    fp.evaluate("document.querySelector('header [data-tab=opus]').click()")
    fp.wait_for_timeout(1500)
    got = []
    for how in ('button', 'space'):
        for second in (False, True):
            fp.evaluate("Opus.go(10);App.letGo()")
            fp.evaluate('()=>{let n=0;while(Game.Z.gate!==11&&n++<9e4)Game.tick(.1)}')
            if second:
                fp.evaluate('()=>{const n=Troupe.now();let i=0;while(Troupe.now()===n&&i++<900)Game.tick(.1)}')
            o = fp.evaluate('ORDERS.findIndex(o=>o.id===Opus.state().order)')
            if how == 'button':
                fp.click('#opus .olet')
            else:
                fp.evaluate("document.body.dispatchEvent(new KeyboardEvent('keydown',{key:' ',bubbles:true}))")
            fp.wait_for_timeout(200)
            s = fp.evaluate('[Opus.state().gate,App.state().god,ORDERS.findIndex(o=>o.id===Opus.state().order)]')
            got.append((how, second, s, s == [12 if second else 11, False, o] and ('That was the Great Work' in fp.inner_text('#opus')) == second and fp.inner_text('#opus .ogo .on') == ('Go round again' if second else 'And then?')))
            if second:
                fp.click('#opus .ogo .on')
                got.append((how, 'and round again', fp.evaluate('[Opus.state().gate,ORDERS.findIndex(o=>o.id===Opus.state().order)]') == [0, (o + 1) % 5]))
    check('once Go round again has come, taking hold again shows the page after the twelfth gate', all(g[-1] for g in got) and not broke, (got, broke))
    c2.close()
    # the names of the five orders fit on their buttons
    for w, h in ((360, 638), (780, 330), (1024, 600), (1366, 768)):
        c2 = b.new_context(viewport={'width': w, 'height': h})
        fp = c2.new_page()
        fp.goto(URL)
        fp.wait_for_timeout(1000)
        fp.click('header [data-tab=opus]')
        fp.wait_for_timeout(1500)
        r = fp.evaluate("[...document.querySelectorAll('.ords button')].map(e=>{const s=e.querySelector('span').getBoundingClientRect(),q=e.getBoundingClientRect();return[e.innerText,s.left-q.left,q.right-s.right]})")
        check(f'the names of the orders fit their buttons at {w} by {h}', len(r) == 5 and all(x[1] >= 2 and x[2] >= 2 for x in r), r)
        c2.close()
    # three taps on the glass in the same place open Opus
    for w, h in ((360, 753), (780, 360), (1366, 768)):
        c2 = b.new_context(viewport={'width': w, 'height': h}, has_touch=True)
        fp = c2.new_page()
        broke = []
        fp.on('pageerror', lambda e: broke.append(str(e)))
        fp.goto(URL)
        fp.wait_for_timeout(700)
        opus = lambda: fp.evaluate('Opus.on()')

        def taps(n, gap=150, dx=0, at=None):
            x, y = at or fp.evaluate("(()=>{const r=document.getElementById('cv').getBoundingClientRect(),G=Game.size();return[r.left+G.cx,r.top+G.cy]})()")
            for i in range(n):
                fp.touchscreen.tap(x + dx * i, y)
                fp.wait_for_timeout(gap)
            fp.wait_for_timeout(1500)
            return opus()

        def back():
            fp.evaluate("document.querySelector('header [data-tab=play]').click()")
            fp.wait_for_timeout(1500)

        got = [not taps(2), not taps(3, gap=900), not taps(3, dx=25)]
        got.append(taps(4))  # one tap too many doesn't open the doors again
        fp.evaluate("document.querySelector('#doors [data-value]').dispatchEvent(new MouseEvent('click',{bubbles:true}))")
        fp.wait_for_timeout(1500)
        got.append(not opus())
        ring = fp.evaluate("(()=>{const r=document.getElementById('cv').getBoundingClientRect(),G=Game.size();return[r.left+G.cx+G.R*.9*Math.sin(.26),r.top+G.cy-G.R*.9*Math.cos(.26)]})()")
        got.append(not taps(3, at=ring))  # a gate on the wheel is still a gate
        fp.evaluate("document.querySelector('header [data-tab=cabinet]').click()")
        got.append(taps(3))
        back()
        fp.evaluate('App.letGo()')
        got += [taps(3), fp.evaluate('App.state().god')]  # let go stays let go
        back()
        fp.evaluate("document.getElementById('full').click()")
        fp.wait_for_timeout(700)
        got.append(taps(3))
        back()
        fp.evaluate('Game.Z.full=true;Game.redraw()')  # the open picture, without the wheel
        fp.wait_for_timeout(400)
        wee = fp.evaluate("document.getElementById('wee').checkVisibility()")
        got += [not taps(3, at=(30, 24)), fp.evaluate("document.getElementById('wee').checkVisibility()") != wee]
        got.append(taps(3))
        check(f'three taps in the same place on the glass open Opus, and nothing less does, at {w} by {h}', all(got) and not broke, (got, broke))
        c2.close()
    # in full screen, nothing moves until the doors have met over Play's wheel. Then the wheel goes to its place in Opus
    for w, h in ((360, 753), (780, 360), (1366, 768)):
        c2 = b.new_context(viewport={'width': w, 'height': h})
        fp = c2.new_page()
        broke = []
        fp.on('pageerror', lambda e: broke.append(str(e)))
        fp.goto(URL)
        fp.wait_for_timeout(600)
        fp.evaluate("document.getElementById('full').click()")
        fp.wait_for_timeout(600)
        spot = "(()=>{const r=document.getElementById('cv').getBoundingClientRect(),G=Game.size();return[r.left+G.cx,r.top+G.cy,G.R]})()"
        value = "[...document.querySelectorAll('#doors [data-value]')].map(e=>{const r=e.getBoundingClientRect();return[r.left+r.width/2,r.top+r.height/2]})"
        mid = "(()=>{const r=document.getElementById('stage').getBoundingClientRect();return[r.left+r.width/2,r.top+r.height/2]})()"
        doors = "(e=>[e.offsetWidth,e.offsetHeight])(document.querySelector('.leaf'))"
        press = lambda k: fp.evaluate(f"document.querySelector('header [data-tab={k}]').click()")
        near = lambda a, c, by=3: all(abs(x - y) <= by for x, y in zip(a, c))
        got = []
        for box, wee, let in ((0, 0, 0), (1, 0, 0), (1, 1, 0), (1, 1, 1)):
            fp.evaluate(f"(()=>{{if((document.getElementById('cap').getAttribute('aria-expanded')==='true')!=={str(bool(box)).lower()})document.getElementById('cap').click();if(App.state().god!=={str(bool(let)).lower()})App.letGo();Game.Z.folds=1}})()")
            fp.wait_for_timeout(200)
            if fp.evaluate("document.getElementById('wee').checkVisibility()") != bool(wee):
                fp.mouse.click(30, 24)
            fp.wait_for_timeout(1500)
            a = fp.evaluate(spot)
            press('opus')
            seen = []
            for _ in range(5):
                fp.wait_for_timeout(150)
                if fp.evaluate("document.body.classList.contains('moving')"):
                    seen.append(near(a, fp.evaluate(spot), .6))
            got.append((box, wee, let, 'two equal doors, half the wheel each', fp.evaluate("(()=>{const[l,r]=[...document.querySelectorAll('.leaf')].map(e=>e.offsetWidth);return!document.body.classList.contains('still')||Math.abs(l-r)<3&&Math.abs(l-Game.size().R/.964)<3})()")))
            size = fp.evaluate(doors)
            met = fp.evaluate(f"(()=>{{const l=[...document.querySelectorAll('.leaf')],t=l.map(e=>e.style.transition);l.forEach(e=>e.style.transition='none');const v={value};l.forEach((e,i)=>e.style.transition=t[i]);return v}})()") if fp.evaluate("document.body.classList.contains('still')") else []
            got.append((box, wee, let, 'still', len(seen) > 1 and all(seen)))
            got.append((box, wee, let, 'the doors meet on the wheel', not met or all(near(a, m) for m in met)))
            fp.wait_for_timeout(1900)
            m = fp.evaluate(mid)
            rest = fp.evaluate(doors)
            got.append((box, wee, let, 'the doors are square, and keep their size', size, rest, not met or abs(rest[0] * 2 - rest[1]) < 2 and all(abs(x - y) <= y * .03 + 1 for x, y in zip(size, rest))))
            got.append((box, wee, let, 'then it is in its place, with the words', all(near(m, v) for v in fp.evaluate(value)) and fp.is_visible('#opus .ogo .on') and not fp.evaluate("document.querySelectorAll('.still,.glide,.leaf[style],.leaf svg[style]').length")))
            press('play')
            fp.wait_for_timeout(250)
            shut = fp.evaluate("document.querySelector('#doors').classList.contains('closed')&&!document.getElementById('cv').checkVisibility()")
            fp.wait_for_function("!document.querySelector('#doors').classList.contains('closed')")
            seen = []
            for _ in range(5):
                fp.wait_for_timeout(120)
                seen.append(near(a, fp.evaluate(spot), 1))
            got.append((box, wee, let, 'coming back, the doors open only once they are over the wheel', bool(shut) and all(seen)))
            fp.wait_for_timeout(1500)
            got.append((box, wee, let, 'and back', near(a, fp.evaluate(spot), 1) and not fp.is_visible('.leaf.l') and fp.evaluate("document.querySelectorAll('.still,.part,.moving,.leaf[style]').length") == 0))
        press('opus')  # called back, or full screen left, before the doors have met
        fp.wait_for_timeout(300)
        press('play')
        fp.wait_for_timeout(1500)
        got.append(('called back', fp.evaluate("document.querySelectorAll('.still,.leaf[style]').length") == 0 and not fp.is_visible('.leaf.l')))
        press('opus')  # and turned back to Opus before the doors have opened
        fp.wait_for_timeout(2300)
        press('play')
        fp.wait_for_timeout(200)
        press('opus')
        fp.wait_for_timeout(1500)
        m = fp.evaluate(mid)
        got.append(('back to Opus', all(near(m, v) for v in fp.evaluate(value)) and fp.is_visible('#opus .ogo .on') and fp.evaluate("document.body.classList.contains('shut')")))
        press('play')
        fp.wait_for_timeout(2300)
        press('opus')
        fp.wait_for_timeout(300)
        fp.evaluate("document.getElementById('fsMenu').click()")
        fp.wait_for_timeout(2200)
        m = fp.evaluate(mid)
        got.append(('out of full screen', fp.evaluate("document.querySelectorAll('.still,.leaf[style]').length") == 0 and all(near(m, v) for v in fp.evaluate(value)) and fp.is_visible('#opus .ogo .on')))
        check(f'in full screen the wheel stays still until the doors have met, at {w} by {h}', all(g[-1] for g in got) and not broke, ([g for g in got if not g[-1]], broke))
        c2.close()
    # the Easter egg: in Play and the Cabinet, in full screen or not, a tap near the top left shows and hides the small dancer
    for w, h in ((360, 753), (780, 360), (1366, 768)):
        c2 = b.new_context(viewport={'width': w, 'height': h})
        fp = c2.new_page()
        fp.goto(URL)
        fp.wait_for_timeout(700)
        see = lambda: (fp.wait_for_timeout(350), fp.is_visible('#wee'))[1]
        tap = lambda x=30: fp.mouse.click(x, 24)
        out = lambda x=24: fp.mouse.click(x, 76)  # the same place out of full screen, under the tabs
        kept = lambda k: fp.evaluate(f"localStorage.getItem('unwork-dance:dancer-{k}')")
        fold = lambda n: fp.evaluate(f'Game.Z.folds={n}')
        fold(1)
        got = [not see(), kept('one') is None]
        out(fp.evaluate('Game.size().W') - 24)  # the top right does nothing
        got += [not see(), kept('one') is None]
        for k in ('play', 'cabinet'):
            fp.click(f'header [data-tab={k}]')
            out()
            got += [see(), kept('one') == 'shown']
            out()
            got += [not see(), kept('one') == 'hidden']
        out()
        fp.click('header [data-tab=opus]')
        fp.wait_for_timeout(1500)
        got.append(not see())
        fp.click('header [data-tab=play]')
        fp.wait_for_timeout(1500)
        got.append(see())
        clear = "(()=>{const q=i=>document.getElementById(i).getBoundingClientRect(),W=q('wee'),T=q('stage'),G=Game.size(),h=i=>{const a=q(i);return a.width&&W.left<a.right&&a.left<W.right&&W.top<a.bottom&&a.top<W.bottom};const x=Math.max(0,G.cx-W.right+T.left+3),y=Math.max(0,G.cy-W.bottom+T.top+3);return!!(W.width>=50&&W.bottom<=T.bottom&&!h('snd')&&!h('breathe')&&!h('open')&&!(G.round&&Math.hypot(x,y)<G.R))})()"
        for _ in range(3 if h > w else 1):  # each Breathe size
            fp.wait_for_timeout(350)
            got.append(fp.evaluate(clear))
            out()
            got.append(not see())
            out()
            got.append(see())
            if h > w:
                fp.click('#breathe')
        out()
        got.append(not see())
        fp.evaluate("localStorage.removeItem('unwork-dance:dancer-one')")
        fp.click('#let')
        fp.click('#full')
        got.append(not see())
        fold(3)
        got += [see(), kept('many') is None]
        inks = fp.evaluate("(()=>{const c=document.getElementById('wee'),d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;for(let i=3;i<d.length;i+=4)n+=d[i]>99;return n/(c.width*c.height)})()")
        got.append(inks > .02)
        fold(1)
        got.append(not see())
        tap(w - 85)  # nor does the top right in full screen
        got += [not see(), kept('one') is None]
        for _ in range(2):
            tap()
            got += [see(), kept('one') == 'shown']
            tap()
            got += [not see(), kept('one') == 'hidden']
        fold(5)
        got.append(see())
        tap(30)
        got += [not see(), kept('many') == 'hidden', fp.evaluate('App.state().god')]
        fold(1)
        tap()
        got.append(see())
        fp.reload()
        fp.wait_for_timeout(700)
        fold(1)
        fp.click('#full')
        got.append(see())
        fold(7)
        got.append(not see())
        tap()
        got.append(see())
        fp.click('#fsMenu')
        got.append(see())  # it stays on leaving
        fp.click('#full')
        fold(1)
        got.append(see())
        check(f'the small dancer has a choice for one fold and one for several, at {w} by {h}', all(got), got)
        if w == 360:
            fp.click('#cap')
            fp.wait_for_timeout(1100)
            top = lambda: fp.evaluate("(()=>{const G=Game.size(),B=document.getElementById('fsBox').getBoundingClientRect();return[Math.round(G.cy-G.R),Math.round(B.top-G.cy-G.R),document.getElementById('cv').getBoundingClientRect().top]})()")
            low = top()
            tap(30)
            fp.wait_for_timeout(250)
            mid = fp.evaluate("document.getElementById('cv').getBoundingClientRect().top")
            fp.wait_for_timeout(1000)
            high = top()
            check('the wheel glides down for the small dancer, and back to the middle without it', low[1] < 14 and abs(high[0] - high[1] + 8) < 6 and mid > 5 and low[2] == high[2] == 0, (low, mid, high))
            tap(30)
            fp.click('#cap')
            fp.click('#fsMenu')
            fp.click('#let')
            roll = "(()=>{const n=Array(13).fill(0);for(let i=0;i<12000;i++){App.given();n[Game.Z.folds]++}return n})()"
            fp.evaluate('Game.Z.folds=1')
            out()
            fold(2)
            out()
            few = fp.evaluate(roll)
            for n in (2, 1):
                fold(n)
                out()
            fp.click('#full')
            fp.wait_for_timeout(300)
            many = fp.evaluate(roll)
            half = sum(many[2:]) / 12000
            check('with the small dancer showing, the glass folds half the time, 2 to 12 alike', .46 < half < .54 and all(350 < n < 760 for n in many[2:]) and sum(few[2:]) / 12000 < .12, (few, many))
            fold(1)
        hits = []
        for box in (0, 1):
            if box:
                fp.click('#cap')
            for full in ('false', 'true'):
                fp.evaluate(f'Game.Z.full={full};Game.redraw()')
                fp.wait_for_timeout(400)
                hits.append(fp.evaluate("(()=>{const r=i=>document.getElementById(i).getBoundingClientRect(),W=r('wee'),G=Game.size(),h=a=>W.width&&a.height&&W.left<a.right&&a.left<W.right&&W.top<a.bottom&&a.top<W.bottom;const x=Math.max(0,G.cx-W.right+3),y=Math.max(0,G.cy-W.bottom+3);return[Math.round(W.width),!!(h(r('fsMenu'))||h(r('fsBox'))||h(r('cap'))||G.round&&Math.hypot(x,y)<G.R)]})()"))
        if h > w:
            check('beside an open dance box on a phone, the small dancer has a fair size', hits[2][0] >= 80, hits)
        check(f'the small dancer covers nothing at {w} by {h}', not any(x[1] or x[0] < 50 for x in hits), hits)
        c2.close()
    # the Easter egg in Opus: a tap above Next gate shows and hides the small dancer
    for w, h in ((360, 638), (360, 753), (780, 330), (1366, 664)):
        c2 = b.new_context(viewport={'width': w, 'height': h})
        fp = c2.new_page()
        broke = []
        fp.on('pageerror', lambda e: broke.append(str(e)))
        fp.goto(URL)
        fp.click('header [data-tab=opus]')
        fp.wait_for_timeout(1500)
        fp.evaluate('Opus.go(0)')
        small = w < 1000
        see = lambda: (fp.wait_for_timeout(200), fp.evaluate("(()=>{const c=document.getElementById('ofae');if(!c)return'';const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;for(let i=3;i<d.length;i+=4)n+=d[i]>99;return n/(c.width*c.height)>.02?c.parentElement.id||'head':'blank'})()"))[1]
        def tap(sel='.ogo .on', dx=-20, dy=-20):
            fp.evaluate("s=>{const e=document.querySelector(s);if(e&&s!=='.ogo .on')e.scrollIntoView({block:'end'})}", sel)
            r = fp.evaluate("s=>{const r=document.querySelector(s).getBoundingClientRect();return[r.left,r.top,r.right,r.bottom]}", sel)
            fp.mouse.click(r[2] + dx, r[1] + dy if sel == '.ogo .on' else (r[1] + r[3]) / 2)
        got = [see() == '']
        fp.mouse.click(*fp.evaluate("(()=>{const r=document.querySelector('.ohead').getBoundingClientRect();return[r.left+20,r.top+30]})()"))
        got.append(see() == '')  # the words on the left do nothing
        tap()
        got += [see() == 'head', fp.evaluate("localStorage.getItem('unwork-dance:dancer-opus')") == 'shown', not fp.evaluate('App.state().god')]
        got.append(fp.evaluate("(()=>{const q=s=>document.querySelector(s).getBoundingClientRect(),c=q('#ofae'),n=q('.ogo .on');return c.right<=n.right+1&&c.left>=n.left&&c.bottom<=n.top})()"))
        got.append(fp.evaluate("ORDERS.flatMap(o=>{document.querySelector(`[data-order=${o.id}]`).click();return GATES.map((g,i)=>{Opus.go(i);return document.querySelector('.ogo').getBoundingClientRect().bottom<=innerHeight})}).every(Boolean)"))
        was = fp.evaluate('Opus.state().way')
        fp.click('#opus .olet')
        got += [see() == ('oway' if small else 'head'), fp.evaluate('Troupe.now().step.id') == was]
        if small:
            got.append(fp.evaluate("(()=>{const q=i=>document.getElementById(i).getBoundingClientRect(),c=q('ofae'),b=q('oway');return c.left>=b.left+b.width/2-1&&c.right<b.right})()"))
            box = "document.getElementById(innerWidth>600?'side':'panel')"
            got.append(fp.evaluate("()=>STEPS.filter(s=>{const c=document.getElementById('oway'),q=c.querySelectorAll('p');c.querySelector('h3').textContent=s.name;q[1].textContent=s.text;Opus.settle();const r=c.getBoundingClientRect(),p=" + box + ".getBoundingClientRect();return Math.abs(p.bottom-r.bottom-6)>2||r.top<p.top}).map(s=>s.name)") == [])
            tap('#oway')
            got += [see() == '', fp.is_visible('#oway'), fp.evaluate('App.state().god')]
            tap('#oway')
            got += [see() == 'oway', fp.evaluate('App.state().god')]
            fp.set_viewport_size({'width': h + 120 if h < w else 780, 'height': 330} if h > w else {'width': 360, 'height': 638})
            fp.wait_for_timeout(300)
            got.append(see() == 'oway')
            fp.set_viewport_size({'width': w, 'height': h})
            fp.wait_for_timeout(300)
        else:
            tap()
            got += [see() == '', fp.evaluate('App.state().god')]
            tap()
            got.append(see() == 'head')
        fp.evaluate('Game.turn(1)')
        got.append(see() == ('oway' if small else 'head'))
        fp.evaluate('App.takeBack();Opus.go(12)')
        got.append(see() == '')
        fp.reload()
        fp.click('header [data-tab=opus]')
        fp.evaluate('Opus.go(3)')
        got.append(see() == 'head')
        check(f'the small dancer in Opus, above Next gate or in half the dance box, at {w} by {h}', all(got) and not broke, (got, broke))
        c2.close()
    # Opus carries on with Play's movement at the same gate, and chooses for itself after that
    c2 = b.new_context(viewport={'width': 360, 'height': 638})
    fp = c2.new_page()
    fp.goto(URL)
    fp.evaluate("localStorage.setItem('unwork-dance:dancer-opus','shown')")
    fp.reload()
    fp.wait_for_timeout(700)
    fp.evaluate("Object.defineProperty(window,'lent',{get:()=>Opus.state().way||null});0")
    now, lent, tab = (lambda: fp.evaluate('Troupe.now().step.id')), (lambda: (fp.wait_for_timeout(150), fp.evaluate('lent'))[1]), (lambda k: (fp.click(f'header [data-tab={k}]'), fp.wait_for_timeout(1500)))
    got = []
    for god in (False, True):
        if god:
            fp.click('#let')
            fp.wait_for_timeout(300)
        for g in range(4):  # several, because one could match by chance
            tab('play')
            fp.evaluate(f'Game.Z.course={g / 4 + .05};Game.gate({g * 3})')
            fp.wait_for_timeout(400)
            if not god:
                fp.evaluate(f'Opus.go({g * 3})')  # where Opus was left, with another movement
                fp.wait_for_timeout(200)
            tab('opus')
            a = now()
            got.append((god, g, 'carried', lent() == a and (not god or fp.evaluate(f"document.querySelector('#oway h3').textContent===STEPS.find(s=>s.id==='{a}').name"))))
            tab('play')
            got.append((god, g, 'and back', now() == a))
            fp.evaluate("Game.Z.world='industry'")  # where they dance local movements in any colour
    fp.evaluate('App.takeBack()')
    tab('play')
    fp.evaluate('Game.Z.course=.05')
    fp.wait_for_timeout(400)
    a = now()
    fp.click('header [data-tab=opus]')
    fp.evaluate('Game.Z.course=.6')  # Play is due another movement as the doors close
    fp.wait_for_timeout(1500)
    got.append(('held as the doors close', now() == a and lent() == a))
    tab('play')
    got.append(('and Play still has it', now() == a and fp.evaluate('Game.stage()') == 0))
    fp.evaluate('App.letGo();Game.Z.course=.05')  # well clear of the next colour
    for god in (True, False):  # Play carries on where Opus left off
        if not god:
            fp.evaluate('App.takeBack()')
        for g in range(3):
            tab('opus')
            fp.evaluate(f'Opus.go({g * 4 + 1})')
            a = lent()
            lit = fp.evaluate("(()=>{document.querySelector('[data-order=rounds]').click();return[...new Set([...document.querySelectorAll('.leaf.l svg [data-hue]')].map(e=>RESPONSES.findIndex((r,k)=>[...document.querySelectorAll(`.leaf.l g[data-resp=\"${k}\"]>path:first-child`)].some(q=>q.getAttribute('d')===e.getAttribute('d')))))]})()")
            if god:
                fp.evaluate('Opus.state().gate') == g * 4 + 1 or got.append(('walked', False))
            a = lent()
            tab('play' if g else 'cabinet')
            s = fp.evaluate(f"(s=>[s.gate===Game.Z.gate,s.hue===Game.stage(),s.hue])(STEPS.find(s=>s.id==='{a}'))")
            got.append((god, g, 'Play goes on from Opus', now() == a and s[0] and s[1] and lit == [[1, 2, 0, 3][s[2]]]))
    fp.click('#let') if not fp.evaluate('App.state().god') else None
    tab('opus')
    fp.evaluate('App.takeBack();Opus.go(5)')
    got.append(('walked on', fp.evaluate('STEPS.find(s=>s.id===lent).gate') == 5 if lent() else False))
    picks = set()
    for _ in range(40):  # every colour's movements, not only Play's
        fp.evaluate('Opus.go(6);Opus.go(5)')
        fp.wait_for_timeout(50)
        picks.add(fp.evaluate('STEPS.find(s=>s.id===lent).hue'))
    got.append(('in the colour it has come to', picks == {fp.evaluate('Game.stage()')}))
    check("Opus carries on with Play's movement at the same gate, and then chooses for itself", all(x[-1] for x in got), got)
    c2.close()
    # while let go, one clock runs Play, the Cabinet and Opus: the same 36 minutes, wherever they're watched from
    c2 = b.new_context(viewport={'width': 360, 'height': 638})
    fp = c2.new_page()
    broke = []
    fp.on('pageerror', lambda e: broke.append(str(e)))
    fp.goto(URL)
    fp.evaluate("localStorage.setItem('unwork-dance:dancer-opus','shown')")
    fp.reload()
    fp.wait_for_timeout(600)
    fp.click('#again')
    fp.click('#let')
    fp.wait_for_timeout(4200)  # until the dials have settled
    fp.click('header [data-tab=opus]')
    fp.wait_for_timeout(1500)
    r = fp.evaluate("""()=>{for(const d of DIALS)if(d[0]!=='hour')Game.Z.dial[d[0]]=d[4];Game.begin();const seen=new Set(),orders=new Set(),ages=[];const foot=()=>{const p=document.getElementById('panel').getBoundingClientRect(),c=document.getElementById('oway').getBoundingClientRect();return Math.abs(p.bottom-c.bottom-6)<2&&c.top>=p.top};let T=0,g=-1,trips=0,same=true,put=true,colour=true,age=0,was=null,moves=0;
      while(T<9000){const q=Opus.state();if(q.gate!==g){if(g===11){trips++;if(trips===4)break}g=q.gate;seen.add(g+'-'+Game.stage());orders.add(q.order)}
        same=same&&q.gate===Game.Z.gate&&q.way===Troupe.now().step.id&&document.querySelector('#oway h3').textContent===Troupe.now().step.name;colour=colour&&Troupe.now().hue===Game.stage();
        if(Troupe.now()!==was){if(was)ages.push(age);was=Troupe.now();age=0;moves++;put=put&&foot()}age+=.1;T+=.1;Game.tick(.1)}
      return{T,put,seen:seen.size,orders:orders.size,same,colour,longest:Math.max(...ages),moves}}""")
    check('let go in Opus, the 48 gates and colours take 36 minutes, as in Play', abs(r['T'] / 60 - 36) < 1 and r['seen'] == 48, r)
    check('with one order for each trip, and the same gate, colour and movement as the faeries', r['orders'] == 4 and r['same'] and r['colour'], r)
    check('and another movement as often as in Play', r['longest'] < 30 and r['moves'] > 90 and r['put'], r)
    got = []
    for to in ('play', 'opus', 'cabinet', 'opus'):  # the clock runs on through the doors, and never goes back
        a = fp.evaluate('[Game.Z.gate,Game.Z.course,Game.opened()]')
        fp.click(f'header [data-tab={to}]')
        fp.wait_for_timeout(2000)
        z = fp.evaluate('[Game.Z.gate,Game.Z.course,Game.opened()]')
        got.append((to, 0 < (z[1] - a[1]) % 1 < .03 and ((z[0] - a[0]) * 3 / 16 + z[2] - a[2] - (z[1] - a[1])) % 1 % 1 < 1e-6 or ((z[0] - a[0]) * 3 / 16 + z[2] - a[2] - (z[1] - a[1])) % 1 > 1 - 1e-6))
    got.append(('the small dancer', fp.evaluate("(()=>{const c=document.getElementById('ofae'),d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;for(let i=3;i<d.length;i+=4)n+=d[i]>99;return n>200})()")))
    was = fp.evaluate('Opus.state().way')
    fp.evaluate('App.takeBack()')
    a = fp.evaluate('[Game.Z.gate,Game.Z.course,Opus.state().way]')
    fp.evaluate('for(let i=0;i<900;i++)Game.tick(.1)')
    got.append(('in control it waits', fp.evaluate('[Game.Z.gate,Game.Z.course,Opus.state().way]') == a and a[2] == was))
    fp.click('#opus .ogo .on')
    way = fp.evaluate('Opus.state().way')
    fp.click('#opus .olet')
    got.append(('Let go carries on with the movement it has', fp.evaluate('Troupe.now().step.id') == way == fp.evaluate('Opus.state().way')))
    check('the clock runs on from pane to pane, and waits in Opus while somebody reads', all(g[-1] for g in got) and not broke, (got, broke))
    c2.close()
    # the response that goes with Play's colour is outlined in Opus, in every order but The wheel
    c2 = b.new_context(viewport={'width': 1366, 'height': 664})
    fp = c2.new_page()
    fp.goto(URL)
    fp.wait_for_timeout(700)
    got = []
    for hue, name in enumerate(('Flight', 'Freeze', 'Fight', 'Flock')):
        fp.click('header [data-tab=play]')
        fp.wait_for_timeout(1500)
        fp.evaluate(f'Game.Z.course={hue / 4 + .05}')
        fp.click('header [data-tab=opus]')
        fp.wait_for_timeout(1500)
        for o in ('wheel', 'dance', 'gold', 'colours', 'rounds'):
            fp.evaluate(f"document.querySelector('[data-order={o}]').click()")
            n = fp.evaluate("([name])=>{const o=ORDERS.find(q=>q.id===Opus.state().order),svg=document.querySelector('.leaf.l svg'),k=RESPONSES.findIndex(r=>r[0]===name),want=svg.querySelectorAll(`g[data-resp=\"${k}\"]>path:first-child`),got=svg.querySelectorAll('[data-hue]');return[got.length,want.length,[...got].every((g,i)=>want[i]&&g.getAttribute('d')===want[i].getAttribute('d'))]}", [name])
            got.append((name, o, n, n[0] == 0 if o == 'wheel' else n[0] == n[1] > 0 and n[2]))
    fp.evaluate("Opus.more(1)")
    got.append(('open', fp.locator('.leaf.l [data-hue]').count() == 0))
    check("Opus outlines the response that goes with Play's colour, but not in Emotions Compass", all(x[-1] for x in got), got)
    c2.close()
    # in Opus the buttons stay where they are on every page, with and without the small dancer
    for w, h in ((360, 638), (360, 753), (780, 330), (780, 360), (1366, 664)):
        c2 = b.new_context(viewport={'width': w, 'height': h})
        fp = c2.new_page()
        fp.goto(URL)
        spots = set()
        for fae in ('hidden', 'shown'):
            fp.evaluate(f"localStorage.setItem('unwork-dance:dancer-opus','{fae}')")
            fp.reload()
            fp.click('header [data-tab=opus]')
            fp.wait_for_timeout(1400)
            spots |= set(fp.evaluate("(()=>{const S=new Set(),see=()=>{const q=s=>{const r=document.querySelector(s).getBoundingClientRect();return[r.left,r.top,r.width].map(Math.round).join()};S.add(q('.olet')+' '+q('.ogo .on'))};for(const o of ORDERS){Opus.start();document.querySelector(`[data-order=${o.id}]`).click();see();for(let i=0;i<13;i++){Opus.turn(1);see()}}for(let i=0;i<4;i++){Opus.more(i);see()}return[...S]})()"))
        check(f'Let go and the button beside it never move in Opus, at {w} by {h}', len(spots) == 1, spots)
        c2.close()
    # Next gate goes round the same cycle as the arrows in Play
    c2 = b.new_context(viewport={'width': 1366, 'height': 664})
    fp = c2.new_page()
    fp.goto(URL)
    fp.wait_for_timeout(600)
    at = '[Game.Z.gate,Game.stage()]'
    fp.click('#again')
    play = [fp.evaluate(at)]
    for _ in range(48):
        fp.click('#next')
        play.append(fp.evaluate(at))
    fp.click('header [data-tab=opus]')
    fp.wait_for_timeout(1400)
    opus, own = [], True
    fp.click('#opus .ogo .on')  # Begin at the top
    opus.append(fp.evaluate(at))
    while len(opus) < 49:
        fp.click('#opus .ogo .on')
        if fp.evaluate('Opus.state().gate') == 12:
            continue
        opus.append(fp.evaluate(at))
        own = own and fp.evaluate('Opus.state().gate===Game.Z.gate')
    there = [opus[-1]]
    for _ in range(11):
        fp.click('#opus .ogo .on')
        there.append(fp.evaluate(at))
    back = [there[-1]]
    for _ in range(11):
        fp.click('#opus [data-step="-1"]')
        back.append(fp.evaluate(at))
    own = own and back == there[::-1]
    check('Next gate in Opus goes round the same 48 gates and colours as in Play', opus == play and own and len({tuple(x) for x in play}) == 48, (play, opus))
    fp.evaluate('Opus.go(4)')
    a = fp.evaluate('Game.stage()')
    fp.click('header [data-tab=play]')
    fp.wait_for_timeout(1400)
    fp.click('#next')
    fp.click('#next')
    on = fp.evaluate(at)
    fp.click('header [data-tab=opus]')
    check('and Opus opens where Play has got to', on[0] == 6 == fp.evaluate('Opus.state().gate') and fp.evaluate(at) == on, on)
    c2.close()
    # the screen is kept on while the app is in view, and not once the sitting is closed
    c2 = b.new_context(viewport={'width': 360, 'height': 753})
    c2.add_init_script("""window.LOCKS=[];window.AWAY=false;Object.defineProperty(document,'hidden',{get:()=>AWAY});
      Object.defineProperty(navigator,'wakeLock',{value:{request:async()=>{if(AWAY)throw Error('away');const l=new EventTarget();l.on=true;l.release=async()=>{if(l.on){l.on=false;l.dispatchEvent(new Event('release'))}};LOCKS.push(l);return l}}})""")
    fp = c2.new_page()
    fp.goto(URL)
    held = lambda: (fp.wait_for_timeout(200), fp.evaluate('LOCKS.filter(l=>l.on).length'))[1]
    away = lambda v: fp.evaluate(f"AWAY={v};if(AWAY)LOCKS.forEach(l=>l.release());document.dispatchEvent(new Event('visibilitychange'))")
    got = [held()]
    fp.click('#let')
    got.append(held())
    fp.click('#let')
    got.append(held())
    away('true')
    got.append(held())
    away('false')
    got.append(held())
    fp.evaluate('LOCKS.forEach(l=>l.release())')  # the device takes it back
    got.append(held())
    fp.mouse.click(180, 300)
    got.append(held())
    fp.click('#menu')
    fp.click('#shake')
    got.append(held())
    fp.wait_for_timeout(2600)
    fp.click('#reopen')
    fp.wait_for_timeout(1400)
    got.append(held())
    check('the screen stays on while the app is in view, until the sitting is closed', got == [1, 1, 1, 0, 1, 0, 1, 0, 1], got)
    c2.close()
    # the middle size can have the wheel or not, and remembers which, on its own
    mp = b.new_context(viewport={'width': 360, 'height': 780}).new_page()
    mp.goto(URL)
    mp.wait_for_timeout(700)
    rnd = lambda: (mp.wait_for_timeout(250), mp.evaluate('Game.size().round'))[1]
    got = [rnd()]
    for q in ('#breathe', '#open', '#let', '#full', '#fsMenu', '#breathe', '#breathe', '#breathe', '#open'):
        mp.click(q)
        got.append(rnd())
    check('the wheel can show or hide at the middle size', got == [True, False, True, True, True, True, False, True, True, False], got)
    mp.click('#let')
    mp.click('header [data-tab=cabinet]')
    mp.wait_for_timeout(250)
    check('the Cabinet has the wheel button at that size too', mp.is_visible('#open'))
    same = True
    for k in range(6):
        pair = []
        for tab in ('play', 'cabinet'):
            mp.click(f'header [data-tab={tab}]')
            mp.wait_for_timeout(250)
            pair.append(mp.evaluate("[document.getElementById('stage').clientHeight,Game.size().round,Math.round(Game.size().S)]"))
        same = same and pair[0] == pair[1]
        mp.click('#breathe')
        mp.wait_for_timeout(100)
    check('and every size of glass is the same in Play and the Cabinet', same, pair)
    mp.close()
    # every colour can be tapped, across its whole width, with Breathe out of the way
    for w, h in ((360, 640), (360, 780), (412, 891)):
        mp = b.new_context(viewport={'width': w, 'height': h}).new_page()
        mp.goto(URL)
        mp.wait_for_timeout(600)
        off = []
        for way in ('wheel', 'middle', 'let go'):
            if way == 'middle':
                mp.click('#breathe')
                mp.click('#open')
            if way == 'let go':
                mp.click('#let')
            mp.wait_for_timeout(300)
            for i, a in ((0, 0), (1, 90), (3, 270), (2, 150), (2, 165), (2, 180), (2, 195), (2, 210)):
                if way == 'let go' and mp.get_attribute('#let', 'aria-pressed') != 'true':
                    mp.click('#let')
                    mp.wait_for_timeout(300)
                mp.evaluate(f'Game.Z.course=({i}+2.5)%4/4')
                for q in (.68, .75, .8):
                    x, y = mp.evaluate(f"(()=>{{const G=Game.size(),c=document.getElementById('cv').getBoundingClientRect(),a={a}*Math.PI/180;return[c.left+G.cx+Math.sin(a)*G.R*{q},c.top+G.cy-Math.cos(a)*G.R*{q}]}})()")
                    if mp.evaluate(f"document.elementFromPoint({x},{y})?.id") != 'cv':
                        off.append((way, a, q, 'covered'))
                x, y = mp.evaluate(f"(()=>{{const G=Game.size(),c=document.getElementById('cv').getBoundingClientRect(),a={a}*Math.PI/180;return[c.left+G.cx+Math.sin(a)*G.R*.75,c.top+G.cy-Math.cos(a)*G.R*.75]}})()")
                mp.mouse.click(x, y)
                if mp.evaluate('Game.stage()') != i:
                    off.append((way, a, 'not chosen'))
        check(f'every colour can be tapped at {w} by {h}', not off, off[:6])
        mp.close()
    # full screen, from each size and back, with the resize arriving before or after the change
    look = "(()=>{const G=Game.size();return[document.getElementById('stage').clientHeight,G.round,!!G.wide]})()"
    pg.evaluate("document.querySelector('header [data-tab=play]').click()")
    for i in range(3):
        if pg.evaluate("Game.Z.mid>0||Game.Z.small"):
            pg.click('#breathe')
            pg.wait_for_timeout(100)
    for name in ('wheel', 'middle', 'strip'):
        pg.wait_for_timeout(250)
        a = pg.evaluate(look)
        for early in (0, 1):
            pg.click('#full')
            pg.set_viewport_size({'width': 412, 'height': 915})
            pg.wait_for_timeout(350)
            f = pg.evaluate(look)
            pg.click('#open')
            pg.wait_for_timeout(200)
            g = pg.evaluate(look)
            if early:
                pg.set_viewport_size({'width': 412, 'height': 891})
                pg.wait_for_timeout(150)
            pg.click('#fsMenu')
            if not early:
                pg.set_viewport_size({'width': 412, 'height': 891})
            pg.wait_for_timeout(350)
            z = pg.evaluate(look)
            check(f'full screen from the {name}, and back', f[0] > 880 and f[1] == (name == 'wheel') and f[2] == (name != 'wheel') and g[1] != f[1] and z == a, (a, f, g, z))
        pg.click('#breathe')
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
    kept = "Object.keys(localStorage).filter(k=>/^(unwork-dance|great-unwork):/.test(k)).length"
    pg.evaluate("Object.entries({'unwork-dance:word':'Spirit','unwork-dance:laban':'shown','unwork-dance:dancer-one':'shown','unwork-dance:dancer-many':'hidden','unwork-dance:dancer-opus':'shown','unwork-dance:box':'shown','great-unwork:word':'God','dance-wave:test':'kept'}).forEach(([k,v])=>localStorage.setItem(k,v))")
    pg.click('#reload')
    pg.wait_for_timeout(800)
    check('Reload with no connection changes nothing', 'nothing has changed' in pg.inner_text('#reloadSay') and pg.evaluate("caches.keys().then(async k=>k.length===1&&(await (await caches.open(k[0])).keys()).length>20)"))
    check('and keeps what was kept', pg.evaluate(kept) == 7, pg.evaluate(kept))
    pg.evaluate("(()=>{localStorage.clear();localStorage.setItem('unwork-dance:word','Spirit')})()")
    pg.reload()
    pg.wait_for_timeout(1500)
    for w, h in ((800, 360), (1366, 687), (1920, 1000)):
        pg.set_viewport_size({'width': w, 'height': h})
        pg.wait_for_timeout(250)
        q = pg.evaluate("(()=>{const r=i=>document.getElementById(i).getBoundingClientRect(),s=r('stage'),p=r('side');return[s.left,Math.round(s.bottom-innerHeight),Math.round(p.right-innerWidth),Math.round(p.left-s.right),s.width>=p.width]})()")
        check(f'the scene reaches the edge at {w} by {h}', q == [0, 0, 0, 0, True], q)
    pg.set_viewport_size({'width': 412, 'height': 891})
    check('its identity is its own', pg.evaluate("fetch('manifest.webmanifest').then(r=>r.json()).then(m=>m.id==='/Unwork-Dance/')"))
    check('it opens with no connection', pg.evaluate("document.querySelectorAll('.lever').length>10&&Object.values(Art.IMG).every(i=>i.naturalWidth>0)"))
    check('it keeps only the word', pg.evaluate("Object.keys(localStorage).join()==='unwork-dance:word'"))
    errors[:] = [e for e in errors if 'Failed to load resource' not in e]  # the one Reload meets with no connection
    check('no errors at all', not errors, errors[:4])
    cx.set_offline(False)
    errors.clear()
    pg.evaluate("caches.keys().then(async k=>{const c=await caches.open(k[0]),u=new URL('alchemy.js',location.href).href,t=await(await c.match(u)).text();await c.put(u,new Response(t+';window.STALE=1',{headers:{'Content-Type':'text/javascript'}}))})")
    stale = "fetch('alchemy.js').then(r=>r.text()).then(t=>t.includes('STALE'))"
    was = pg.evaluate(stale)
    pg.evaluate("Object.entries({'unwork-dance:word':'Spirit','unwork-dance:laban':'shown','unwork-dance:dancer-one':'shown','unwork-dance:dancer-many':'hidden','unwork-dance:dancer-opus':'shown','unwork-dance:box':'shown','great-unwork:word':'God','dance-wave:test':'kept'}).forEach(([k,v])=>localStorage.setItem(k,v))")
    pg.click('#menu')
    pg.click('#reload')
    pg.wait_for_timeout(3000)
    check('Reload replaces an old copy with the newest', was and not pg.evaluate(stale) and pg.evaluate("document.querySelectorAll('.lever').length>10&&!document.getElementById('sheet').open"))
    check('Reload clears all this app has kept, and nothing of the other apps', pg.evaluate(kept) == 0 and pg.evaluate("localStorage.getItem('dance-wave:test')") == 'kept' and pg.evaluate("App.state().word==='Love'&&!document.body.classList.contains('laban')"), pg.evaluate('JSON.stringify(localStorage)'))
    check('and it is kept for offline again', pg.evaluate("navigator.serviceWorker.ready.then(()=>caches.keys()).then(k=>k.length===1)"))
    check('with no errors', not errors, errors[:3])
    # 3.0: turning, sensual movements, and the two corner boxes
    for w, h in ((360, 638), (1366, 768), (780, 330)):
        c3 = b.new_context(viewport={'width': w, 'height': h})
        q = c3.new_page()
        q.on('pageerror', lambda e: bad.append(f'error: {e}'))
        q.goto(URL)
        q.wait_for_timeout(2500)
        at = f' ({w} by {h})'
        rect = q.evaluate("(()=>{const r=document.querySelector('#stage').getBoundingClientRect();return[r.left,r.top,r.right,r.bottom]})()")

        def twice(x, y):
            q.mouse.click(x, y)
            q.wait_for_timeout(130)
            q.mouse.click(x, y)
            q.wait_for_timeout(700)
        check('both boxes start hidden' + at, not q.is_visible('#sens') and not q.is_visible('#rate'))
        check('no sensual movements until asked for' + at, q.evaluate('Troupe.level()') == 0)
        twice(rect[0] + 26, rect[3] - 26)
        check('two taps bottom left show the sensual box, without sound' + at, q.is_visible('#sens') and not q.evaluate('Sound.isOn()'))
        twice(rect[2] - 14, rect[1] + 14)
        check('two taps top right show the pictures a second' + at, q.is_visible('#rate'))
        said = []
        for _ in range(4):
            q.click('#sens')
            q.wait_for_timeout(600)
            said.append([q.inner_text('#sens'), q.evaluate('Troupe.level()')])
        check('the four choices' + at, said == [['Sensual\nMixed in', 1], ['Sensual\nMore of it', 2], ['Fully\nSensual', 3], ['Sensual\nLeave out', 0]], said)
        for box in ('#sens', '#rate'):
            r = q.evaluate("s=>{const r=document.querySelector(s).getBoundingClientRect();return[r.x+25,r.y+20]}", box)
            twice(*r)
            check(f'two quick taps hide {box}' + at, not q.is_visible(box) and q.evaluate('Game.Z.solid'))
        # 3.0.1: two taps anywhere in the corner hide its box, as they show it: beside the box, or one on it and one beside. The choice stays as it was, and no sound comes on
        def pair(one, two):
            q.mouse.click(*one)
            q.wait_for_timeout(200)
            q.mouse.click(*two)
            q.wait_for_timeout(800)

        def middle(s):
            return q.evaluate("s=>{const r=document.querySelector(s).getBoundingClientRect();return[r.x+r.width/2,r.y+r.height/2]}", s)
        as_was = "[Troupe.level(),Game.Z.solid,Sound.isOn(),document.body.classList.contains('god'),Game.Z.gate]"
        for where, press in (('in the page', None), ('with the glass opened', '#open'), ('in full screen, opened', '#full'), ('in full screen', '#open'), ('let go', '#let')):
            if press == '#let':
                q.keyboard.press('Escape')
                q.evaluate("document.body.classList.contains('fs')&&document.querySelector('#fsMenu').click()")
                q.wait_for_timeout(900)
            if w != 360 and where not in ('in the page', 'in full screen, opened', 'in full screen'):
                if press != '#let':
                    q.click(press)
                continue
            if press:
                q.click(press)
                q.wait_for_timeout(1300)
            for box, far in (('#sens', (1, -1)), ('#rate', (-1, 1))):
                r = q.evaluate("(()=>{const r=document.querySelector('#stage').getBoundingClientRect();return[r.left,r.top,r.right,r.bottom]})()")
                # a place that shows the box and isn't under it
                free = q.evaluate("""([box,l,t,r,b])=>{const sens=box==='#sens',e=document.querySelector(box);e.hidden=false;const q=e.getBoundingClientRect();e.hidden=true;const G=Game.size(),c=[];
                    for(let i=4;i<108;i+=6)for(let j=4;j<100;j+=6){const x=sens?l+i:r-i,y=sens?b-j:t+j;if(x>q.left-4&&x<q.right+4&&y>q.top-4&&y<q.bottom+4)continue;if(document.elementFromPoint(x,y)?.id!=='cv'||G.round&&Math.hypot(x-l-G.cx,y-t-G.cy)<G.R*1.04)continue;c.push([x,y])}return c[c.length>>1]}""", [box, *r])
                say = f' {box}, {where}' + at
                check('there is room beside' + say, bool(free))
                if not free:
                    continue
                twice(*free)
                check('two taps in the corner show' + say, q.is_visible(box))
                if box == '#sens':
                    q.click(box)
                    q.wait_for_timeout(800)
                was = q.evaluate(as_was)
                check('let go or not, as expected' + say, was[3] == (press == '#let'))
                twice(*free)
                check('two taps beside it hide' + say, not q.is_visible(box) and q.evaluate(as_was)[:4] == was[:4])
                ways = [('on it, then beside', box, free), ('beside, then on it', free, box), ('twice on it', box, box)]
                if box == '#sens':
                    ways += [('twice on the sound button', '#snd', '#snd'), ('on it, then the sound button', box, '#snd'), ('the sound button, then on it', '#snd', box)]
                for how, one, two in ways if w == 360 else ways[:1] + ways[3:4]:
                    twice(*free)
                    shown = q.is_visible(box)
                    pair(*[middle(z) if isinstance(z, str) else z for z in (one, two)])
                    now = q.evaluate(as_was)
                    check(f'{how} hides' + say, shown and not q.is_visible(box) and now[:4] == was[:4], [shown, was, now])
                if box == '#sens':
                    q.evaluate('Troupe.level()') and [(twice(*free), [(q.click(box), q.wait_for_timeout(600)) for _ in range(4 - q.evaluate('Troupe.level()'))], twice(*middle(box)))]
            if press != '#let':
                check('sound still comes on with one tap, ' + where + at, (twice(*middle('#snd')), q.is_visible('#sens'), q.click('#snd'), q.wait_for_timeout(700), q.evaluate('Sound.isOn()'))[1::3] == (True, True))
                q.click('#snd')
                q.wait_for_timeout(700)
                twice(*middle('#sens'))
                check('and off again, ' + where + at, not q.evaluate('Sound.isOn()') and not q.is_visible('#sens'))
        q.evaluate("document.body.classList.contains('god')&&document.querySelector('#let').click()")
        q.wait_for_timeout(300)
        q.evaluate("Game.Z.open&&document.querySelector('#open').click()")
        q.click('#let')
        q.wait_for_timeout(4000)
        check('they turn while let go' + at, abs(q.evaluate('Game.Z.turn')) > 5, q.evaluate('Game.Z.turn'))
        q.click('header [data-tab=cabinet]')
        q.evaluate("()=>{const i=document.getElementById('turn');i.value=90;i.dispatchEvent(new Event('input',{bubbles:true}))}")
        q.wait_for_timeout(1800)
        check('the slider turns them, and takes control back' + at, abs(q.evaluate('Game.Z.turn') - 90) < 1 and not q.evaluate("document.body.classList.contains('god')"))
        check('every sensual movement works, and has a gate, a colour and an effort' + at, q.evaluate("SENS.length===97&&new Set(SENS.map(s=>s.gate+'.'+s.hue)).size===48&&SENS.every(s=>M[s.id]&&LABAN[s.id])"))
        q.evaluate('Troupe.sens(3)')
        check('fully sensual is only that' + at, q.evaluate("(()=>{for(let i=0;i<200;i++){Troupe.update(60,1,i%12,i%4,true);if(!Troupe.now().step.sens)return false}return true})()"))
        c3.close()
    # 3.1: in full screen held upright, the space above the dance box does for the sensual box as well as the space below it
    for w, h in ((360, 753), (360, 638)):
        c3 = b.new_context(viewport={'width': w, 'height': h})
        q = c3.new_page()
        q.on('pageerror', lambda e: bad.append(f'error: {e}'))
        q.goto(URL)
        q.wait_for_timeout(1500)
        q.click('#full')
        q.wait_for_timeout(600)
        q.click('#cap')
        q.wait_for_timeout(1300)
        for where in ('with the wheel', 'with the glass opened', 'let go'):
            if where == 'with the glass opened':
                q.click('#open')
                q.wait_for_timeout(600)
            if where == 'let go':
                q.click('#open')
                q.keyboard.press('Space')
                q.wait_for_timeout(1300)
            top = q.evaluate("document.getElementById('fsBox').getBoundingClientRect().top")
            above, below, on = (88, top - 14), (30, h - 28), (37, top - 22)
            state = "[Troupe.level(),Sound.isOn(),document.body.classList.contains('god'),Opus.on(),document.getElementById('fsBox').hidden]"
            got, was = [], q.evaluate(state)
            for one in (above, below):
                for two in (above, below, on):
                    for spot in (one, two):
                        q.mouse.click(*spot)
                        q.wait_for_timeout(130)
                        q.mouse.click(*spot)
                        q.wait_for_timeout(700)
                        got.append(q.is_visible('#sens'))
            now = q.evaluate(state)
            clear = q.evaluate('([x,y])=>Game.hit(x,y-document.getElementById("stage").getBoundingClientRect().top)', list(above))
            check(f'above the dance box and below it, two taps show and hide the sensual box, {where} ({w} by {h})', got == [True, False] * 6 and now == was and clear in ('dark', 'glass'), (got, was, now, clear))
        c3.close()
    # 3.1: the welcome, the first time and after Reload the app, and not otherwise
    for w, h in ((360, 638), (360, 753), (780, 330), (1366, 768)):
        c3 = plain(viewport={'width': w, 'height': h})
        q = c3.new_page()
        q.on('pageerror', lambda e: bad.append(f'error: {e}'))
        q.goto(URL)
        q.wait_for_timeout(1800)
        at = f' ({w} by {h})'
        check('the welcome shows the first time' + at, q.is_visible('#hello h2') and q.evaluate("document.elementFromPoint(innerWidth/2,innerHeight/2).closest('#hello')!=null"))
        check('and fits without scrolling' + at, q.evaluate("(()=>{const e=document.getElementById('hello');return e.scrollHeight<=e.clientHeight&&e.scrollWidth<=e.clientWidth})()"))
        q.keyboard.press('s')
        q.keyboard.press('ArrowRight')
        check('the keys wait behind it' + at, not q.evaluate('Sound.isOn()') and q.evaluate("document.activeElement.id==='hello'&&document.querySelector('.app').inert"))
        q.reload()
        q.wait_for_timeout(1500)
        check('it waits until Come in is pressed' + at, q.is_visible('#hello'))
        q.keyboard.press('Enter')
        q.wait_for_timeout(900)
        check('Come in puts it away, and lets go of nothing' + at, not q.is_visible('#hello') and not q.evaluate("App.state().god||document.querySelector('.app').inert"))
        q.reload()
        q.wait_for_timeout(1500)
        check('it does not come back by itself' + at, not q.is_visible('#hello'))
        q.click('#menu')
        q.evaluate("window.old=1;document.getElementById('reload').click()")
        q.wait_for_function('window.old===undefined')
        q.wait_for_timeout(1500)
        check('Reload the app brings it back' + at, q.is_visible('#hello'))
        c3.close()
    # 3.0: a 4K screen. Only the glass is drawn afresh, and never at more than about two million dots
    c3 = b.new_context(viewport={'width': 3840, 'height': 2160})
    q = c3.new_page()
    q.on('pageerror', lambda e: bad.append(f'error: {e}'))
    q.goto(URL)
    q.wait_for_timeout(2500)
    for name, press in (('in the page', None), ('in full screen', '#full'), ('with the glass opened', '#open')):
        if press:
            q.click(press)
            q.wait_for_timeout(1500)
        d = q.evaluate("['pane','cv'].map(i=>{const c=document.getElementById(i);return c.width*c.height})")
        check('on a 4K screen, no more is drawn than need be, ' + name, 1e5 < d[0] < 2.2e6 and d[1] < 1.6e6, d)
    check('every animal can be drawn from all round', q.evaluate("(()=>{const x=document.createElement('canvas').getContext('2d');try{for(const k in Art.SOLID)for(let a=0;a<360;a+=15)for(let t=0;t<60;t+=7)Art.SOLID[k](x,300,t,a);return Object.keys(Art.SOLID).length===7}catch(e){return false}})()"))
    c3.close()
    pg = b.new_context(viewport={'width': 412, 'height': 891}, reduced_motion='reduce').new_page()
    pg.goto(URL)
    pg.wait_for_timeout(700)
    ms = pg.evaluate("new Promise(r=>{let n=0,t=performance.now();const f=()=>++n<60?requestAnimationFrame(f):r((performance.now()-t)/60);f()})")
    if VERBOSE:
        print(f'     about {ms:.0f} ms a frame here, without a graphics card')
    b.close()
print('All well.' if not bad else f'{len(bad)} to look at: ' + ', '.join(bad))
sys.exit(1 if bad else 0)
