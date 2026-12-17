"""Builds the town interest pages (summer/<slug>.html) from tools/towns.txt.
Run from the repo root: python3 tools/build-interest-pages.py
Every page is the same apart from the town name. Pages are noindex and kept out of the menu and sitemap."""
import re, html, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
towns = [t.strip() for t in (root/'tools/towns.txt').read_text().splitlines() if t.strip()]
head_common = (root/'404.html').read_text()
head = head_common[:head_common.index('<title>')]
fav = re.search(r'<link rel="preload".*?<link rel="stylesheet" href="/assets/style.css">', head_common, re.S).group(0)
header = re.search(r'<a class="skip".*?</header>', head_common, re.S).group(0)
footer = re.search(r'<footer>.*?</footer>', head_common, re.S).group(0)
# Towns with a camp already running (Cook, Dec 15): page is a 'join the list for next summer' sign-up
RUNNING = {'South Denver'}
fav = re.sub(r'<meta property="og:image".*?<meta name="twitter:card"[^>]*>', '', fav, flags=re.S)
OGV = '3'  # bump after rebuilding images/og (node tools/build-og-cards.js) so iMessage/Facebook refetch
def og(img, alt):
    u = f'https://www.altitudebaseballcamps.com/images/og/{img}?v={OGV}'
    return (f'<meta property="og:image" content="{u}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
            f'<meta property="og:image:alt" content="{alt}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{u}">')
slug = lambda t: re.sub(r'[^a-z0-9]+', '-', t.lower()).strip('-')
CSS = """<style>
.ti{background:var(--cream);min-height:calc(100vh - 260px);display:flex;align-items:center;padding:56px 0}
.ti .box{max-width:520px;margin:0 auto;text-align:center}
.ti .logo{display:block;width:min(300px,70vw);height:auto;margin:0 auto 26px;mix-blend-mode:multiply}
.ti h1{font:700 clamp(2.2rem,6vw,3.2rem)/1.02 var(--display);text-transform:uppercase;letter-spacing:.015em;color:var(--navy);margin:0 0 26px}
.ti h1.sr{margin:0}
.ti .lead{font-size:1.15rem;line-height:1.5;color:var(--ink);margin:0 0 22px}
.ti form{display:flex;gap:10px;max-width:460px;margin:0 auto}
.ti form input[type=email]{flex:1;min-width:0}
.ti form .btn{white-space:nowrap;padding:12px 22px}
.ti form[hidden]{display:none}
.ti .hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
.ti .fine{font-size:.85rem;line-height:1.45;color:var(--mute);margin:14px auto 0;max-width:420px}
.ti .fine a{color:inherit}
.ti #jerr{color:#B94A22;font-size:.9rem;margin:10px 0 0}
.ti #jerr:empty{display:none}
.ti .thanks{outline:none;font:700 1.4rem/1.2 var(--display);text-transform:uppercase;letter-spacing:.02em;color:var(--navy)}
.ti .thanks span{display:block;font:400 1rem/1.5 Inter,system-ui,sans-serif;text-transform:none;letter-spacing:0;color:var(--ink);margin-top:6px}
.ti .share{margin:22px auto 0;padding:22px;background:#fff;border:1px solid var(--line);border-radius:14px;max-width:460px}
.ti .share .sh{font:700 1.25rem/1.2 var(--display);text-transform:uppercase;letter-spacing:.02em;color:var(--navy);margin:0 0 6px}
.ti .share p{margin:0 0 14px;color:#2b3645;font-size:.98rem;line-height:1.45}
.ti .sbtns{display:flex;flex-wrap:wrap;gap:10px;justify-content:center}
.ti .sbtns .btn{padding:12px 20px}
.ti .btn.alt{background:transparent;color:var(--clay)}
.ti .share .cnt{margin:12px 0 0;font-size:.88rem;color:var(--mute)}
.ti .share .cnt:empty{display:none}
@media(max-width:520px){.ti form{flex-direction:column}.ti form .btn{width:100%}.ti .sbtns .btn{flex:1 1 100%}}
</style>"""
def page(town):
    t = html.escape(town); s = slug(town)
    run = town in RUNNING
    title = f'{t} Baseball Camps | Summer 2027'
    desc = (f"{t} Baseball Camps is running now. Get an email when summer 2027 registration opens." if run
            else f"Summer 2027 baseball camps are in the works. Get an email if we launch in {t}.")
    lead = (f"{t} Baseball Camps is running now. Join the list and hear first when summer 2027 registration opens." if run
            else f"Summer 2027 camps are in the works. Get an email if we launch in {t}.")
    thanks = ("You'll be the first to hear when summer 2027 registration opens." if run
              else f"If we launch in {t}, you'll be the first to hear.")
    share = (f'<p class="sh">10% off your first camp</p><p>Know other baseball families? Text them your link. When 3 of them join, we\'ll email you a code for 10% off your first {t} camp.</p>' if run
             else f'<p class="sh">Help bring camp to {t}</p><p>The more families who join, the better {t}\'s chances. Text your link to a few friends. When 3 of them join, we\'ll email you a code for 10% off your first camp. <b>The code only counts if a camp launches in {t}.</b></p>')
    fine = ("Free, and doesn't hold a spot." if run else f"Free, and doesn't hold a spot. A camp in {t} isn't confirmed yet.")
    # Gypsum's coach brands his camp Eagle Valley Baseball Camps (Cook, Dec 14)
    lslug, lname = {'gypsum': ('eagle-valley', 'Eagle Valley Baseball Camps')}.get(s, (s, f'{t} Baseball Camps'))
    logo = root/'images/town-logos'/f'{lslug}.png'
    if logo.exists():
        import struct
        w, h = struct.unpack('>II', logo.read_bytes()[16:24])
        top = f'<img class="logo" src="/images/town-logos/{lslug}.png" alt="{lname}" width="{w}" height="{h}"' + (f' style="width:{w}px"' if w < 300 else '') + '>' + f'<h1 class="sr">{lname}</h1>'
    else:
        top = f'<h1>{t} Baseball Camps</h1>'
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="robots" content="noindex,nofollow"><meta name="description" content="{desc}">
<meta property="og:title" content="{'Join the ' + t + ' Baseball Camps list' if run else 'Summer baseball camp in ' + t + '?'}"><meta property="og:description" content="{desc}"><meta property="og:type" content="website"><meta property="og:url" content="https://www.altitudebaseballcamps.com/summer/{s}">{og(f"summer-{s}.png", f"{lname} logo with the words Join the list")}
{fav}{CSS}</head><body>
{header}
<main id="main" class="ti"><div class="wrap"><div class="box">{top}
<p class="lead">{lead}</p>
<form id="join" novalidate{' data-running="1"' if run else ''}><input type="hidden" name="town" value="{t}"><input type="hidden" name="utm_source"><input type="hidden" name="utm_medium"><input type="hidden" name="utm_campaign"><input type="hidden" name="utm_content"><input type="hidden" name="ref">
<div class="hp" aria-hidden="true"><label for="website">Leave blank</label><input id="website" name="website" tabindex="-1" autocomplete="off"></div>
<label class="sr" for="em">Email</label><input id="em" name="email" type="email" autocomplete="email" placeholder="Your email" required><button class="btn" type="submit">Notify me</button></form>
<p id="jerr" role="alert"></p>
<p class="thanks" id="jmsg" tabindex="-1" hidden>You're on the list<span>{thanks}</span></p>
<div class="share" id="share" hidden>{share}
<div class="sbtns"><a class="btn" id="sms" href="#">Text friends</a><button class="btn alt" id="native" type="button" hidden>Share</button><button class="btn alt" id="copy" type="button">Copy link</button></div><p class="cnt" id="count"></p></div>
<p class="fine">{fine} We use your email only to tell you about camps near you. <a href="/privacy">Privacy</a></p>
</div></div></main>
{footer}
<script>document.getElementById("y").textContent=new Date().getFullYear()</script><script src="/assets/interest.js"></script></body></html>
'''
out = root/'summer'; out.mkdir(exist_ok=True)
for t in towns:
    (out/f'{slug(t)}.html').write_text(page(t))
print(len(towns), 'pages')

# /summer: link-in-bio page where a parent picks their town
def index_page():
    items = []
    for town in sorted(t for t in towns if t not in RUNNING):
        t = html.escape(town); s = slug(town)
        lslug = {'gypsum': 'eagle-valley'}.get(s, s)
        img = (f'<img src="/images/town-logos/{lslug}.png" alt="" width="120" height="110" loading="lazy">'
               if (root/'images/town-logos'/f'{lslug}.png').exists() else '')
        items.append(f'<li data-n="{t.lower()}"><a href="/summer/{s}">{img}<span>{t}</span></a></li>')
    css = """<style>
.tp{background:var(--cream);padding:52px 0 64px}
.tp h1{font:700 clamp(2.2rem,6vw,3.4rem)/1.02 var(--display);text-transform:uppercase;letter-spacing:.015em;color:var(--navy);margin:0 0 12px}
.tp .lead{font-size:1.12rem;line-height:1.5;color:var(--ink);max-width:36em;margin:0 0 22px}
.tp input{max-width:360px;margin:0 0 26px}
.tp ul{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:14px}
.tp li a{display:flex;flex-direction:column;align-items:center;gap:8px;padding:14px 10px;background:#fff;border:1px solid var(--line);border-radius:12px;text-decoration:none;color:var(--navy);font:700 .95rem/1.2 var(--display);text-transform:uppercase;letter-spacing:.04em;text-align:center;height:100%}
.tp li a:hover{border-color:var(--clay)}
.tp li img{width:96px;height:auto}
.tp .fine{font-size:.85rem;color:var(--mute);margin:26px 0 0}
.tp #none{color:var(--mute)}
.tp h2.run{font:700 1.15rem/1.2 var(--display);text-transform:uppercase;letter-spacing:.06em;color:var(--navy);margin:0 0 12px}
.tp ul.live{margin-bottom:30px}
.tp li small{font-size:.82rem;color:var(--clay);font-weight:600}
.tp li em{font:600 .72rem/1 Inter,system-ui,sans-serif;font-style:normal;letter-spacing:.08em;text-transform:uppercase;color:#fff;background:#1f7a46;border-radius:999px;padding:5px 10px}
@media(max-width:520px){.tp ul{grid-template-columns:1fr 1fr;gap:10px}.tp li img{width:84px}}
</style>"""
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Summer 2027 baseball camps | Altitude Baseball</title><meta name="robots" content="noindex,nofollow"><meta name="description" content="Summer 2027 baseball camps are in the works across Colorado. Pick your town to get an email if we launch there.">
<meta property="og:title" content="Summer 2027 baseball camps"><meta property="og:description" content="Pick your town to get an email if we launch there."><meta property="og:type" content="website"><meta property="og:url" content="https://www.altitudebaseballcamps.com/summer/"><link rel="canonical" href="https://www.altitudebaseballcamps.com/summer/">{og("summer.png", "Colorado town camp logos with the words Camp near you? Join the list")}
{fav}{css}</head><body>
{header}
<main id="main" class="tp"><div class="wrap"><h1>Summer 2027 baseball camps</h1>
<p class="lead">We're planning camps in towns across Colorado. Pick your town to get an email if we launch there.</p>
<label class="sr" for="q">Find your town</label><input id="q" type="search" placeholder="Find your town" autocomplete="off">
<h2 class="run">Running now</h2><ul class="live"><li data-n="boulder"><a href="https://boulderbaseballcamps.com" target="_blank" rel="noopener"><img src="/images/bbc-logo.png" alt="" width="120" height="110" loading="lazy"><span>Boulder</span><em>Running now</em></a></li>{"".join(f'<li data-n="{html.escape(r).lower()}"><a href="/summer/{slug(r)}"><img src="/images/town-logos/{slug(r)}.png" alt="" width="120" height="110" loading="lazy"><span>{html.escape(r)}</span><em>Running now</em><small>Join the email list</small></a></li>' for r in sorted(RUNNING))}</ul>
<h2 class="run">Join a town's list</h2><ul id="towns">{"".join(items)}</ul><p id="none" hidden>Don't see your town? Email <a href="mailto:info@altitudebaseballcamps.com">info@altitudebaseballcamps.com</a> and tell us where you are.</p>
<p class="fine">Free, and doesn't hold a spot. No camp on this page is confirmed yet. <a href="/privacy">Privacy</a></p></div></main>
{footer}
<script>document.getElementById("y").textContent=new Date().getFullYear();
const q=document.getElementById("q"),li=[...document.querySelectorAll("#towns li, .live li")],none=document.getElementById("none");
q.addEventListener("input",()=>{{const v=q.value.trim().toLowerCase();let n=0;li.forEach(l=>{{const m=l.dataset.n.includes(v);l.hidden=!m;n+=m}});none.hidden=n>0}});</script></body></html>
'''
(out/'index.html').write_text(index_page())
print('index page')
