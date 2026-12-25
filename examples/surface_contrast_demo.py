#!/usr/bin/env python3
"""Anonymous browser probe: a global dark-theme token leaks onto fixed light paper.
Optional: Python 3, Playwright, Pillow, and Chromium. No product inputs or network."""
import argparse, hashlib, io, json, math, re
from collections import Counter
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

HTML = """<!doctype html><meta charset="utf-8"><title>Surface token example</title>
<style>
* {box-sizing:border-box}
body {margin:0;padding:38px;background:#dae0e5;font-family:Arial,sans-serif}
body[data-theme=night]{background:#293245}
.panel {width:340px;margin-bottom:22px;padding:22px;border-radius:18px}
.surface-light {background:linear-gradient(126deg,#fff4df,#efe2c6)}
.surface-dark {background:linear-gradient(126deg,#303a4e,#263249)}
.panel h1 {margin:0 0 16px;font-size:20px;color:var(--heading)}
.surface-light {--heading:#293544;--normal:#485669;--selected:#273747}
.surface-dark {--heading:#eaf1fb;--normal:#dbe4f3;--selected:#ffffff}
.control-strip {display:flex;gap:10px}
.control-strip button {flex:1;min-height:44px;padding:8px;border:0;border-radius:7px;background:transparent;color:var(--normal);font:600 15px Arial,sans-serif}
.control-strip button[aria-pressed=true] {color:var(--selected);border-bottom:3px solid currentColor;padding-bottom:5px}
.control-strip button:focus-visible {outline:2px solid currentColor;outline-offset:2px}
/* Deliberate defect: dark-theme shared component owns colors, but not the actual surface. */
body[data-theme=night] .control-strip {--normal:#dbe4f3;--selected:#ffffff}
body[data-theme=night] .control-strip button {text-shadow:0 1px 1px #11131c50}
/* Narrow fix: the surface that owns the light background also owns its text tokens. */
body[data-fix=yes] .surface-light .control-strip {--normal:#485669;--selected:#273747}
body[data-fix=yes] .surface-light .control-strip button {text-shadow:none}
/* Fixed-only example has no theme switch or component tokens at all. */
.fixed-only {background:#f6e8d1;color:#233343;font:600 15px Arial,sans-serif;padding:20px;width:340px}
.fixed-only button {background:transparent;border:1px solid #233343;color:inherit;font:inherit;min-height:44px}
</style><body><div class="panel surface-light"><h1>Paper organiser</h1>
 <div class="control-strip" role="group" aria-label="Paper sections"><button aria-pressed="true">Notes</button><button aria-pressed="false">Files</button></div>
</div><div class="panel surface-dark"><h1>Dark toolbar</h1>
 <div class="control-strip" role="group" aria-label="Toolbar sections"><button aria-pressed="true">View</button><button aria-pressed="false">Search</button></div>
</div><script>
document.querySelectorAll('.control-strip').forEach(g=>g.addEventListener('click',e=>{
 if(e.target.tagName!=='BUTTON')return;
 g.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(b===e.target)));
}));
</script>"""

def luminance(rgb):
    c = [v / 255 for v in rgb]
    c = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c]
    return .2126*c[0] + .7152*c[1] + .0722*c[2]

def contrast(a, b):
    low, high = sorted((luminance(a), luminance(b)))
    return (high + .05) / (low + .05)

def rgb(css):
    v = [float(n) for n in re.findall(r"[\d.]+", css)]
    if len(v) != 3 and not (len(v) == 4 and v[3] == 1):
        raise ValueError("Example requires opaque foreground: " + css)
    return tuple(round(x) for x in v[:3])

def measure(page, selector, out, name):
    loc = page.locator(selector)
    items = loc.evaluate_all("""elements=>elements.map(e=>{
      const s=getComputedStyle(e),range=document.createRange();
      range.selectNodeContents(e);const b=range.getBoundingClientRect();
      let opacity=1;for(let n=e;n;n=n.parentElement)opacity*=Number(getComputedStyle(n).opacity);
      return {label:e.textContent,selected:e.getAttribute('aria-pressed'),color:s.color,
       shadow:s.textShadow,background:s.background,opacity,font:s.font,
       rect:[b.x,b.y,b.width,b.height]};})""")
    visible = page.screenshot(path=out / (name+"-visible.png"))
    previous = loc.evaluate_all("els=>els.map(e=>e.getAttribute('style'))")
    loc.evaluate_all("els=>els.forEach(e=>{e.style.setProperty('color','transparent','important');e.style.setProperty('text-shadow','none','important')})")
    isolated = page.screenshot(path=out / (name+"-diagnostic-background.png"))
    loc.evaluate_all("(els,p)=>els.forEach((e,i)=>p[i]===null?e.removeAttribute('style'):e.setAttribute('style',p[i]))", previous)
    vis, bg = (Image.open(io.BytesIO(b)).convert("RGB") for b in (visible, isolated))
    for r in items:
        x,y,w,h=r["rect"]; clip=(math.ceil(x),math.ceil(y),math.floor(x+w),math.floor(y+h))
        pixels=list(bg.crop(clip).getdata()); rendered=list(vis.crop(clip).getdata()); assert pixels and len(pixels)==len(rendered)
        fg=rgb(r["color"])
        r["minimumContrast"]=min(contrast(fg,p) for p in pixels) # no rounding for gate
        r["backgroundSampleTop"]=Counter(pixels).most_common(2)
        r["nearFullInkPixels"]=sum(math.dist(a,fg)<=6 and math.dist(a,b)>8 for a,b in zip(rendered,pixels))
        r["samples"]=len(pixels)
        r["contrastPass"]=r["minimumContrast"]>=4.5 and r["opacity"]==1
    strip = page.locator(selector.rsplit(" ",1)[0]).first.screenshot(path=out / (name+"-control.png"))
    return {"items":items,"renderedControlSha256":hashlib.sha256(strip).hexdigest()}

def run(args):
    out=Path(args.output);out.mkdir(parents=True,exist_ok=True)
    cases={};fixed={}
    with sync_playwright() as p:
        options={"headless":True}
        if args.chromium:options["executable_path"]=args.chromium
        browser=p.chromium.launch(**options)
        version=browser.version
        for theme in ("day","night"):
            for fix in ("no","yes"):
                page=browser.new_page(viewport={"width":440,"height":500},device_scale_factor=1)
                page.set_content(HTML);page.evaluate("([theme,fix])=>{document.body.dataset.theme=theme;document.body.dataset.fix=fix}",[theme,fix])
                for choice in (0,1):
                    for surface in ("light","dark"):
                        sel=f".surface-{surface} .control-strip button"
                        page.locator(sel).nth(choice).click();page.mouse.move(2,2)
                        assert page.locator(sel).nth(choice).get_attribute("aria-pressed")=="true"
                        key=f"{theme}-{fix}-{choice}-{surface}"
                        cases[key]=measure(page,sel,out,key)
                page.close()
        # A separate, intentionally day-only surface has no theme override or nested shared strip.
        for fix in ("no","yes"):
            page=browser.new_page(viewport={"width":440,"height":500},device_scale_factor=1)
            page.set_content(HTML);page.evaluate("fix=>{document.body.dataset.theme='day';document.body.dataset.fix=fix;document.body.innerHTML='<div class=fixed-only><button>Download</button></div>'}",fix)
            fixed[fix]=measure(page,".fixed-only button",out,f"fixed-day-only-{fix}");page.close()
        browser.close()
    def contrast_ok(prefix):return all(r["contrastPass"] for k,v in cases.items() if k.startswith(prefix) for r in v["items"])
    negative=[r for k,v in cases.items() if k.startswith("night-no-") and k.endswith("-light") for r in v["items"]]
    assert len(negative)==4 and all(not r["contrastPass"] for r in negative),negative
    passed=[r for k,v in cases.items() if not(k.startswith("night-no-") and k.endswith("-light")) for r in v["items"]]
    assert all(r["contrastPass"] and r["nearFullInkPixels"]>0 for r in passed),passed
    for theme in ("day","night"):
        for choice in (0,1):
            old,new=(cases[f"{theme}-{f}-{choice}-dark"] for f in ("no","yes"))
            assert old==new,(theme,choice,old,new)
            for r in cases[f"{theme}-yes-{choice}-light"]["items"]:assert r["shadow"]=="none"
    assert fixed["no"]==fixed["yes"] and all(x["contrastPass"] for x in fixed["yes"]["items"])
    report={"browser":version,"standard":"WCAG 2.2 SC 1.4.3 ordinary text 4.5:1; non-rounded measured gate; not an overall accessibility certification.","negativeExpected":len(negative),"negativeDetected":sum(not r["contrastPass"] for r in negative),"positiveExpected":len(passed),"positivePassed":sum(r["contrastPass"] for r in passed),"negativeRatios":[r["minimumContrast"] for r in negative],"positiveRatioMin":min(r["minimumContrast"] for r in passed),"darkControlUnchanged":True,"fixedDayOnlyUnchanged":True,"cases":cases,"fixed":fixed,"scope":"Independent toy markup. Opaque foreground; actual screenshot background sampled with only the text/shadow hidden temporarily; representative browser, not project or device proof."}
    (out/"report.json").write_text(json.dumps(report,indent=2))
    print(json.dumps({k:v for k,v in report.items() if k not in ("cases","fixed")},indent=2))
if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--chromium", default=None, help="Optional executable path for already-installed Chromium")
    ap.add_argument("--output",default="surface-contrast-evidence")
    run(ap.parse_args())
