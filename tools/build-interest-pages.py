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
.ti .hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
.ti .fine{font-size:.85rem;line-height:1.45;color:var(--mute);margin:14px auto 0;max-width:420px}
.ti .fine a{color:inherit}
.ti #jerr{color:#B94A22;font-size:.9rem;margin:10px 0 0}
.ti #jerr:empty{display:none}
.ti .thanks{outline:none;font:700 1.4rem/1.2 var(--display);text-transform:uppercase;letter-spacing:.02em;color:var(--navy)}
.ti .thanks span{display:block;font:400 1rem/1.5 var(--body,inherit);text-transform:none;letter-spacing:0;color:var(--ink);margin-top:6px}
@media(max-width:520px){.ti form{flex-direction:column}.ti form .btn{width:100%}}
</style>"""
def page(town):
    t = html.escape(town); s = slug(town)
    title = f'{t} Baseball Camps | Summer 2027'
    desc = f"Summer 2027 baseball camps are in the works. Get an email if we launch in {t}."
    # Gypsum's coach brands his camp Eagle Valley Baseball Camps (Cook, Dec 14)
    lslug, lname = {'gypsum': ('eagle-valley', 'Eagle Valley Baseball Camps')}.get(s, (s, f'{t} Baseball Camps'))
    logo = root/'images/town-logos'/f'{lslug}.png'
    if logo.exists():
        import struct
        w, h = struct.unpack('>II', logo.read_bytes()[16:24])
        top = f'<img class="logo" src="/images/town-logos/{lslug}.png" alt="{lname}" width="{w}" height="{h}"><h1 class="sr">{lname}</h1>'
    else:
        top = f'<h1>{t} Baseball Camps</h1>'
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="robots" content="noindex,nofollow"><meta name="description" content="{desc}">
<meta property="og:title" content="{t} Baseball Camps"><meta property="og:description" content="{desc}"><meta property="og:type" content="website"><meta property="og:url" content="https://www.altitudebaseballcamps.com/summer/{s}">
{fav}{CSS}</head><body>
{header}
<main id="main" class="ti"><div class="wrap"><div class="box">{top}
<p class="lead">Summer 2027 camps are in the works. Get an email if we launch in {t}.</p>
<form id="join" novalidate><input type="hidden" name="town" value="{t}"><input type="hidden" name="utm_source"><input type="hidden" name="utm_medium"><input type="hidden" name="utm_campaign"><input type="hidden" name="utm_content">
<div class="hp" aria-hidden="true"><label for="website">Leave blank</label><input id="website" name="website" tabindex="-1" autocomplete="off"></div>
<label class="sr" for="em">Email</label><input id="em" name="email" type="email" autocomplete="email" placeholder="Your email" required><button class="btn" type="submit">Notify me</button></form>
<p id="jerr" role="alert"></p>
<p class="thanks" id="jmsg" tabindex="-1" hidden>You're on the list<span>If we launch in {t}, you'll be the first to hear.</span></p>
<p class="fine">Free, and doesn't hold a spot. A camp in {t} isn't confirmed yet. We use your email only to tell you about camps near you. <a href="/privacy">Privacy</a></p>
</div></div></main>
{footer}
<script>document.getElementById("y").textContent=new Date().getFullYear()</script><script src="/assets/interest.js"></script></body></html>
'''
out = root/'summer'; out.mkdir(exist_ok=True)
for t in towns:
    (out/f'{slug(t)}.html').write_text(page(t))
print(len(towns), 'pages')
