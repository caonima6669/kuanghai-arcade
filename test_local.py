import asyncio, time, subprocess, os, sys, json
from playwright.async_api import async_playwright

ROOT = os.path.expanduser('~/kuanghai-arcade')
PORT = 8137
BASE = 'http://127.0.0.1:%d' % PORT
OUT = os.path.expanduser('~/kuanghai-arcade/.shots')
os.makedirs(OUT, exist_ok=True)

async def run_game(p, gid, wait_boot=120, shot_prefix=''):
    b = await p.chromium.launch(executable_path="/opt/vm/preinstall/ms-playwright/chromium-1169/chrome-linux/chrome", args=["--no-sandbox","--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist","--autoplay-policy=no-user-gesture-required"])
    ctx = await b.new_context(viewport={"width":900,"height":800}, has_touch=True)
    pg = await ctx.new_page()
    reqs = []
    pg.on('request', lambda r: reqs.append(r.url))
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.goto(BASE + '/index.html?t=%d' % int(time.time()), wait_until='domcontentloaded', timeout=60000)
    await pg.wait_for_timeout(1500)
    # 海报是否都加载出来
    imgs = await pg.evaluate("()=>Array.from(document.querySelectorAll('.poster img')).map(i=>[i.getAttribute('alt'), i.naturalWidth])")
    print(gid, 'posters', imgs, flush=True)
    await pg.click('.game[data-id="%s"]' % gid)
    await pg.wait_for_timeout(800)
    await pg.click('#playBtn')
    t0 = time.time()
    started = False
    while time.time() - t0 < wait_boot:
        await pg.wait_for_timeout(1000)
        if await pg.query_selector('#game .ejs_start_button'):
            break
        # 错误提示？
        e = await pg.evaluate("()=>document.getElementById('ldErr') && document.getElementById('ldErr').textContent")
        if e: print('LDERR', e, flush=True); break
    el = await pg.query_selector('#game .ejs_start_button')
    print(gid, 'start btn', bool(el), 'after %.0fs' % (time.time() - t0), flush=True)
    if el:
        await el.click()
        t1 = time.time()
        while time.time() - t1 < wait_boot:
            await pg.wait_for_timeout(1000)
            st = await pg.evaluate("()=>{const e=window.EJS_emulator; return !!(e&&e.started)}")
            if st: started = True; break
        print(gid, 'started', started, 'after %.0fs' % (time.time() - t1), flush=True)
        await pg.wait_for_timeout(22000)
    await pg.screenshot(path=os.path.join(OUT, shot_prefix + gid + '.png'))
    ext = sorted(set([u for u in reqs if not u.startswith(BASE) and not u.startswith('data:') and not u.startswith('blob:')]))
    print(gid, 'external requests:', ext[:20], 'count', len(ext), flush=True)
    print(gid, 'pageerrors:', errs[:5], flush=True)
    info = await pg.evaluate("()=>({mem: (window.EJS_emulator && window.EJS_emulator.gameManager && window.EJS_emulator.gameManager.Module) ? 'ok':'no', st: document.getElementById('stMeta') ? document.getElementById('stMeta').textContent : ''})")
    print(gid, 'info', info, flush=True)
    await b.close()
    return started

async def main():
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    await asyncio.sleep(1)
    try:
        async with async_playwright() as p:
            r1 = await run_game(p, 'kof97', wait_boot=150, shot_prefix='loc_')
            r2 = await run_game(p, 'kov', wait_boot=150, shot_prefix='loc_')
            r3 = await run_game(p, 'mslug3', wait_boot=200, shot_prefix='loc_')
            r4 = await run_game(p, 'punisher', wait_boot=150, shot_prefix='loc_')
            print('RESULT', {'kof97(2parts)': r1, 'kov(single zip)': r2, 'mslug3(4parts)': r3, 'punisher(single)': r4}, flush=True)
    finally:
        srv.terminate()

asyncio.run(main())