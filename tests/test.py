"""Release tests. Run: python3 tests/test.py [live url]"""
import http.server, threading, functools, pathlib, sys, os, tempfile, shutil
from playwright.sync_api import sync_playwright
root = pathlib.Path(__file__).resolve().parent.parent
LIVE = sys.argv[1] if len(sys.argv) > 1 else None
fails = []
def ok(name, cond, info=""):
    print(("PASS " if cond else "FAIL ") + name, "" if cond else info)
    if not cond: fails.append(name)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
if LIVE: URL = LIVE; tmp = None
else:
    tmp = tempfile.mkdtemp(); shutil.copytree(root, tmp + "/parla", ignore=shutil.ignore_patterns(".git"))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=tmp)); threading.Thread(target=srv.serve_forever, daemon=True).start()
    URL = f"http://127.0.0.1:{srv.server_port}/parla/"
MIC = """window.SpeechRecognition = window.webkitSpeechRecognition = class { start(){ window.__lang=this.lang; setTimeout(()=>{ this.onresult({results:[[{transcript:window.__say||'ciao'}]]}); this.onend(); },20);} stop(){} abort(){} };"""
RUN = r"""async (day0) => {
  const RealDate = Date, wait = () => new Promise(r => setTimeout(r, 0)); const out = [];
  for (let n = 0; n < 58; n++) {
    const base = new RealDate(day0).getTime() + n * 864e5;
    window.Date = class extends RealDate { constructor(...a) { a.length ? super(...a) : super(base); } static now() { return base; } };
    const want = PLAN[S.pos]; $("#home") ? $("#home").click() : go("home"); await new Promise(r => setTimeout(r, 15));
    $("#start").click(); await new Promise(r => setTimeout(r, 15));
    let guard = 0;
    while (guard++ < 300) {
      const st = ses.steps[ses.i], nx = $("#next");
      if (st === "wrap") break;
      if (st === "new") nx.click();
      else if (st === "dialogue" || st === "catch") { const o = [...document.querySelectorAll("[data-k]:not(:disabled)")];
        if (o.length) { const k = +o[0].dataset.k, a = st === "catch" ? ses.ears[ses.res.ears.i].a : ses.res.dlg.q[k].a; o.find(x => +x.dataset.k === k && +x.dataset.j === a).click(); } else nx.click(); }
      else if (st === "review" || st === "say") { if (nx) nx.click(); else { const list = st === "review" ? ses.rev.map(r => r.it) : ses.say.map(s => s[1]); $("#" + st).value = list[ses.res[st].i]; $("#" + st + "-go").click(); } }
      else if (st === "role") { if (nx) nx.click(); else { const rp = ses.rps[ses.r]; $("#rp").value = rp.slots[cur(rp)].hint; $("#rp-go").click(); } }
      await wait();
    }
    if (S.pos !== n + 1) return { n, kind: want.kind, pos: S.pos, step: ses && ses.steps[ses.i], text: $("#v-session").innerText.slice(0, 900) };
  }
  window.Date = RealDate; $("#home").click(); await new Promise(r => setTimeout(r, 30));
  return { pos: S.pos, log: S.log.length, home: $("#v-home").innerText };
}"""
with sync_playwright() as p:
    d = tempfile.mkdtemp()
    ctx = p.chromium.launch_persistent_context(d, headless=True, viewport={"width": 360, "height": 740}, color_scheme="light", service_workers="allow")
    ctx.add_init_script(MIC); g = ctx.new_page(); errs = []; reqs = []
    g.on("pageerror", lambda e: errs.append(str(e))); g.on("console", lambda m: errs.append(m.text) if m.type == "error" else None); g.on("request", lambda r: reqs.append(r.url))
    g.goto(URL); g.evaluate("async()=>{localStorage.setItem('gym_v1','keep'); await caches.open('workbox-precache-gym')}")
    # setup starts empty
    ok("setup opens first, with no name filled in", g.input_value("#wz") == "")
    g.fill("#wz", "Test"); g.click("#wz-go"); g.click("[data-v=f]"); ok("no default country", g.input_value("#wz") == ""); g.select_option("#wz", "Austria"); g.click("#wz-go"); ok("no default city", g.input_value("#wz") == ""); g.fill("#wz", "Paris"); g.click("#wz-go"); ok("no default job", g.input_value("#wz") == ""); g.select_option("#wz", "a teacher"); g.click("#wz-go"); g.click("[data-v='20']")
    ok("setup progress line", g.locator("#v-home .steps .on").count() == 7); g.click("#wz-go"); g.wait_for_selector("#start")
    ok("starts at zero", g.evaluate("S.pos===0&&S.log.length===0&&S.secs===0&&!Object.keys(S.cards).length"))
    ok("lessons use the setup answers", "Vengo dall'Austria" in g.evaluate("JSON.stringify(L[1].ph)") and "Parigi" in g.evaluate("JSON.stringify(L[1].ph)"))
    # checking
    for name, ref, ans, want in [("exact answer", "Per due persone", "per 2 persone", "correct"), ("wrong number", "Per due persone, alle otto", "per tre persone, alle otto", "wrong"), ("wrong time", "Alle otto", "alle nove", "wrong"), ("wrong direction", "A sinistra", "a destra", "wrong"), ("wrong place to sit", "Fuori, per favore", "dentro, per favore", "wrong"), ("small typo", "Vorrei cambiare la prenotazione", "vorrei cambiare la prenotazone", "almost")]:
        r = g.evaluate("([a,b])=>localCheck([a],b).v", [ref, ans]); ok(f"check: {name} is {want}", r == want, r)
    ok("check: wrong city rejected", g.evaluate("!fills(sl('','','','',['roma']),'Un biglietto per Firenze',true)"))
    ok("check: wrong name rejected, own name accepted", g.evaluate("!fills(sName(),'A nome Bianchi',true)&&fills(sName(),'A nome Test',true)"))
    ok("check: digital time accepted", g.evaluate("(()=>{for(let i=0;i<200;i++){const s=sTime(),m=s.task.match(/(\\d+)(:30)?/),h=+m[1]+12;if(!fills(s,'alle '+h+(m[2]?':30':':00'),true)||fills(s,'alle '+(h===22?19:h+1)+(m[2]?':30':''),true))return false}return true})()"))
    # voice
    g.click("#start"); g.click("#next"); g.wait_for_selector("[data-k]"); 
    for k in range(g.evaluate("L[0].quiz.length")): g.click(f"[data-k='{k}'] >> nth=0")
    g.click("#next"); g.evaluate("window.__say = ses.say[0][1]"); g.click("#say-mic"); g.wait_for_function("document.querySelector('#say')?.value"); g.click("#say-go")
    ok("spoken answer is checked in Italian", g.evaluate("window.__lang") == "it-IT" and "Correct" in g.inner_text("#fb"))
    g.click("#next"); g.fill("#say", "banana"); g.click("#say-go"); ok("missed phrase comes back tomorrow", g.evaluate("S.cards[ses.say[1][1]].due===addDays(dayStr(),1)")); ok("wrong answer shows the right one", g.evaluate("ses.say[1][1]") in g.inner_text("#fb"))
    g.reload(); g.wait_for_selector("#fb"); ok("reload keeps the session", g.evaluate("ses.res.say.i===1"))
    g.evaluate("ses=null;dropSes();S={...fresh(),name:'Test',prof:S.prof};save();location.hash='home'"); g.wait_for_timeout(100)
    r = g.evaluate(RUN, "2027-01-04T10:00:00"); ok("all 58 sessions can be finished", r.get("pos") == 58 and "You finished" in r.get("home", ""), r)
    g.reload(); g.wait_for_selector("#start"); ok("progress survives a reload", g.evaluate("S.pos") == 58)
    # backup
    for pw in ["", "segreto"]:
        g.goto(URL + "#profile"); g.wait_for_selector("#bk-make"); g.fill("#bk-p", pw); g.click("#bk-make"); g.wait_for_function("document.querySelector('#bk').value.startsWith('PARLA')"); code = g.input_value("#bk")
        g.evaluate("S=fresh();save()"); g.reload(); g.evaluate("S.prof={g:'m',from:'Austria',city:'Roma',job:'a cook'};location.hash='profile';route()"); g.wait_for_selector("#bk")
        if pw: g.fill("#bk", code); g.fill("#bk-p", "x"); g.click("#bk-load"); g.wait_for_function("document.querySelector('#bk-n').textContent"); ok("wrong password is refused", g.evaluate("S.pos") == 0)
        g.fill("#bk", code); g.fill("#bk-p", pw); g.click("#bk-load"); g.wait_for_function("document.querySelector('#bk-n').textContent.startsWith('Restored')"); ok(f"backup restores {'with' if pw else 'without'} password", g.evaluate("S.pos") == 58)
    # layout
    for v in ["home", "lessons", "progress", "profile"]:
        g.goto(URL + "#" + v); g.wait_for_timeout(60); ok(f"no sideways scroll: {v}", g.evaluate("document.documentElement.scrollWidth<=innerWidth"))
    # install and offline
    g.evaluate("navigator.serviceWorker.ready.then(()=>0)"); g.wait_for_timeout(300); c = ctx.new_cdp_session(g)
    m = c.send("Page.getAppManifest"); ok("manifest has no errors", m["errors"] == [], m["errors"])
    e = c.send("Page.getInstallabilityErrors")["installabilityErrors"]; ok("Chrome says it is installable", e == [], e)
    ok("nothing loads from other sites", all(u.startswith((URL.split("/parla")[0], "data:", "blob:")) for u in reqs), [u for u in reqs if URL.split("/parla")[0] not in u][:3])
    if not LIVE:
        f = pathlib.Path(tmp + "/parla/index.html"); f.write_text(f.read_text().replace('VERSION = "', 'VERSION = "9.')); g.reload(); ok("an update shows on the next open", g.evaluate("VERSION").startswith("9."))
        f.write_text(f.read_text().replace('VERSION = "9.', 'VERSION = "10.')); g.goto(URL + "#profile"); g.evaluate("location.hash='profile';route()"); g.wait_for_timeout(1200); f.write_text(f.read_text().replace('VERSION = "10.', 'VERSION = "11.'))
        before = g.evaluate("localStorage.getItem('parla-v2')"); g.click("#reload"); g.wait_for_function("VERSION.startsWith('11.') && document.querySelector('#reload-n')?.textContent.includes('latest version.')")
        ok("Reload app applies an update and stays on Profile", "Version 11." in g.inner_text("#v-profile")); ok("Reload app keeps progress", g.evaluate("localStorage.getItem('parla-v2')") == before)
        ok("Reload app saves the new page for offline use", g.evaluate("(async()=>(await (await caches.match('./')).text()).includes('VERSION = \"11.'))()"))
        srv.shutdown(); srv.server_close()
    ctx.set_offline(True); errs_before = len(errs); g.goto(URL); g.wait_for_selector("#start"); ok("opens offline with progress and fonts", g.evaluate("S.pos===58&&document.fonts.check('700 16px \"Atkinson Hyperlegible\"')")); g.evaluate("location.hash='profile'"); g.click("#reload"); g.wait_for_function("document.querySelector('#reload-n').textContent.startsWith('Couldn')"); ok("Reload app explains when offline and can be retried", g.is_enabled("#reload")); ctx.set_offline(False); del errs[errs_before:]
    # delete data, Gym untouched
    g.evaluate("location.hash='profile'"); g.wait_for_selector("#reset"); g.click("#reset"); g.click("#reset"); g.wait_for_timeout(100)
    ok("delete removes PARLA data only", g.evaluate("!localStorage.getItem('parla-v2')&&localStorage.getItem('gym_v1')==='keep'")); ok("Gym's offline files untouched", g.evaluate("caches.has('workbox-precache-gym')"))
    ok("no script errors", errs == [], errs[:5]); ctx.close()
src = (root / "index.html").read_text(); ok("no personal details or Claude code in the page", not any(w in src.lower() for w in ["claude", "arnold", "pismarovic"]))
print("\n" + ("ALL PASSED" if not fails else f"{len(fails)} FAILED: {fails}")); os._exit(bool(fails))
