#!/usr/bin/env python3
"""Genera los recursos visuales autocontenidos del perfil."""
from base64 import b64encode
from html import escape
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets"
BG, VIOLET, ICE, WHITE = "#08090D", "#8C829F", "#9BA3B0", "#F3F4F6"

def font(family, filename, weight=400):
    data = b64encode((ASSETS / "fonts" / filename).read_bytes()).decode()
    return f"@font-face{{font-family:'{family}';font-weight:{weight};src:url(data:font/woff2;base64,{data}) format('woff2')}}"

FONTS = {
    "title": font("Space Grotesk", "space-grotesk-700.woff2", 700),
}
CSS = """
.title{font-family:'Space Grotesk',Arial,sans-serif;font-weight:700}
.pulse{animation:pulse 4s ease-in-out infinite}
.signal{stroke-dasharray:6 22;animation:signal 15s linear infinite}
.flicker{animation:pulse 7s ease-in-out infinite}
.border-trace{stroke-dasharray:35 965;animation:borderTrace 13s linear infinite}
.halo{transform-origin:center;transform-box:fill-box;animation:halo 7s ease-in-out infinite}
.drift{animation:drift 13s ease-in-out infinite}
@keyframes borderTrace{to{stroke-dashoffset:-1000}}
@keyframes halo{0%,100%{opacity:.18;transform:scale(.88)}50%{opacity:.58;transform:scale(1.12)}}
@keyframes drift{0%,100%{transform:translateX(-15px);opacity:.13}50%{transform:translateX(20px);opacity:.27}}
@keyframes pulse{0%,100%{opacity:.45}50%{opacity:1}}
@keyframes signal{to{stroke-dashoffset:-280}}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}
"""
DEFS = f"""
<radialGradient id="bg" cx="67%" cy="43%" r="78%"><stop stop-color="#15151D"/><stop offset=".58" stop-color="#101116"/><stop offset="1" stop-color="{BG}"/></radialGradient>
<radialGradient id="aura"><stop stop-color="#51465F" stop-opacity=".16"/><stop offset=".5" stop-color="#444451" stop-opacity=".08"/><stop offset="1" stop-color="#08090D" stop-opacity="0"/></radialGradient>
<linearGradient id="title-ink" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#FFFFFF"/><stop offset="1" stop-color="#D5D8DF"/></linearGradient>
<linearGradient id="edge"><stop stop-color="#464750"/><stop offset=".55" stop-color="#24262F"/><stop offset="1" stop-color="#38343F"/></linearGradient>
<linearGradient id="trace"><stop stop-color="#53505C" stop-opacity="0"/><stop offset=".3" stop-color="{ICE}"/><stop offset=".65" stop-color="{VIOLET}"/><stop offset="1" stop-color="#53505C" stop-opacity="0"/></linearGradient>
<pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse"><path d="M28 0H0V28" fill="none" stroke="{ICE}" stroke-opacity=".03"/><circle cx="0" cy="0" r="1" fill="{VIOLET}" opacity=".07"/></pattern>
<filter id="glow" x="-35%" y="-35%" width="170%" height="170%"><feGaussianBlur stdDeviation="3"/><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="muted"><feColorMatrix type="saturate" values=".48"/></filter>
<filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="14"/></filter>
"""

def text(x,y,value,size=18,color=WHITE,cls="mono",extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" class="{cls}" {extra}>{escape(value)}</text>'

def panel(w,h):
    return f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="25" fill="url(#bg)" stroke="url(#edge)" stroke-width="1.4"/><rect x="2" y="2" width="{w-4}" height="{h-4}" rx="24" fill="url(#grid)"/>'

def save(name,w,h,title,body,fonts=(),css=""):
    style="".join(FONTS[f] for f in fonts)+CSS+css
    (ASSETS/name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title"><title id="title">{escape(title)}</title><defs>{DEFS}<style>{style}</style></defs>{body}</svg>\n')

def embedded_image(filename, x, y, width, height):
    data=b64encode((ASSETS/filename).read_bytes()).decode()
    return f'<image x="{x}" y="{y}" width="{width}" height="{height}" href="data:image/webp;base64,{data}" preserveAspectRatio="xMidYMid slice"/>'

def hero(w=1120,h=285):
    mobile=w<900
    art_width=230 if mobile else 354
    x=art_width+24 if mobile else art_width+36
    title_size=57 if mobile else 76
    intro_size=25 if mobile else 30
    b=panel(w,h)
    b+=f'<clipPath id="hero-clip"><rect x="2" y="2" width="{w-4}" height="{h-4}" rx="24"/></clipPath><linearGradient id="art-fade" x1="0" y1="0" x2="1" y2="0"><stop stop-color="#101116" stop-opacity="0"/><stop offset="1" stop-color="#101116"/></linearGradient>'
    b+='<g clip-path="url(#hero-clip)">'+embedded_image("sombras-avatar.webp",2,2,art_width,h-4)
    b+=f'<rect x="{art_width-64}" y="2" width="66" height="{h-4}" fill="url(#art-fade)"/>'
    b+=f'<path d="M{art_width+10} 19H{w-25}V{h-19}H{art_width+10}" fill="none" stroke="{VIOLET}" stroke-opacity=".16"/>'
    b+=f'<path d="M{w-176} 38h110l18 18h24M{w-176} 247h110l18-18h24" fill="none" stroke="{VIOLET}" stroke-opacity=".15"/>'
    b+=f'<path d="M{x} 222H{w-42}" stroke="{VIOLET}" stroke-opacity=".3"/><path class="signal" d="M{x} 222H{w-42}" fill="none" stroke="url(#trace)" stroke-width="2.5" filter="url(#glow)"/>'
    b+=text(x,122 if mobile else 126,"Miguel-acr",title_size,"url(#title-ink)","title")
    b+=text(x+2,170 if mobile else 176,"Bienvenido",intro_size,"#A0A1A9","title")
    b+=f'<path d="M{x+2} 191h46" stroke="{ICE}" stroke-width="2.5" stroke-linecap="round" class="pulse"/><path d="M{x+57} 191h72" stroke="{VIOLET}" stroke-opacity=".28" stroke-width="1"/><path class="signal" d="M{x+57} 191h72" stroke="{VIOLET}" stroke-width="2" stroke-linecap="round"/>'

    for i in range(5):
        px=x+((i*109)%max(1,w-x-45));py=25+(i*67)%240
        if 80<py<185 and px<x+350:continue
        b+=f'<circle cx="{px}" cy="{py}" r="{.8+i%2*.4}" fill="{VIOLET}" opacity=".38" class="flicker" style="animation-delay:-{i*.6}s"/>'
    b+=f'</g><rect class="border-trace" x="1.5" y="1.5" width="{w-3}" height="{h-3}" rx="24" pathLength="1000" stroke="{ICE}" opacity=".32" stroke-width="1.4" fill="none" filter="url(#glow)"/>'
    return b

def divider():
    path="M5 14H245l28-8h145l25 8h234l25 8h145l28-8h240"
    b=f'<path d="{path}" fill="none" stroke="#3B3843" stroke-width="1.2"/><path d="{path}" class="signal" fill="none" stroke="url(#trace)" stroke-width="1.6"/>'
    b+=f'<g transform="translate(560 14)"><path d="M0 -8 8 0 0 8 -8 0Z" fill="{BG}" stroke="{VIOLET}" stroke-width="1.6"/><circle r="2.5" fill="{ICE}" class="pulse"/></g>'
    for x,y in ((273,6),(847,22)):
        b+=f'<circle cx="{x}" cy="{y}" r="2.4" fill="{VIOLET}" class="pulse" filter="url(#glow)"/>'
    return b

def scene():
    w,h=1120,374
    b=panel(w,h)
    b+=f'<clipPath id="scene-clip"><rect x="2" y="2" width="{w-4}" height="{h-4}" rx="24"/></clipPath><linearGradient id="vignette" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#04040E" stop-opacity=".26"/><stop offset=".32" stop-color="#04040E" stop-opacity="0"/><stop offset=".74" stop-color="#04040E" stop-opacity="0"/><stop offset="1" stop-color="#04040E" stop-opacity=".45"/></linearGradient>'
    b+='<g clip-path="url(#scene-clip)"><g filter="url(#muted)">'+embedded_image("ejercito-sombras.webp",2,2,w-4,h-4)+'</g>'
    b+=f'<rect x="2" y="2" width="{w-4}" height="{h-4}" fill="#050609" opacity=".23"/><rect x="2" y="2" width="{w-4}" height="{h-4}" fill="url(#vignette)"/>'

    b+=f'<ellipse class="halo" cx="560" cy="227" rx="188" ry="136" fill="url(#aura)" opacity=".35"/>'
    b+=f'<g class="drift" fill="none" stroke-linecap="round" filter="url(#soft)"><path d="M-40 310C100 268 180 326 320 290S475 284 532 304" stroke="#5A4B68" stroke-width="19"/><path d="M600 306C730 266 820 320 960 287S1100 302 1180 280" stroke="#4B4958" stroke-width="15"/></g>'
    for i in range(24):
        x=32+(i*137)%1056;y=24+(i*71)%326
        color=ICE if i%4==0 else VIOLET
        b+=f'<g class="ember" style="animation-delay:-{i*.19:.2f}s"><circle cx="{x}" cy="{y}" r="{.8+(i%3)*.45}" fill="{color}" opacity=".4" filter="url(#glow)"/></g>'
    for x,mirror in ((25,1),(1095,-1)):
        b+=f'<g transform="translate({x} 26) scale({mirror} 1)" fill="none" stroke="{ICE}" stroke-opacity=".35"><path d="M0 62V0h90M0 18h120"/><path d="M0 295v26h90"/><circle cx="90" cy="0" r="3" fill="{VIOLET}" class="pulse"/></g>'
    b+=f'<path d="M34 352H295l26-11h478l26 11h261" stroke="{VIOLET}" stroke-opacity=".38" fill="none"/><path class="signal" d="M34 352H295l26-11h478l26 11h261" stroke="url(#trace)" stroke-width="2.5" fill="none"/>'
    b+='</g><rect x="1.5" y="1.5" width="1117" height="371" rx="24" fill="none" stroke="url(#edge)" stroke-width="1.5"/>'+f'<rect class="border-trace" x="1.5" y="1.5" width="1117" height="371" rx="24" pathLength="1000" stroke="{VIOLET}" opacity=".32" stroke-width="1.4" fill="none"/>'
    return b

def nav_button(label,icon,accent):
    w,h=238,54
    icons={
        "folder": '<path d="M13 16h13l4 5h14v19H13Z"/>',
        "shield": '<path d="M28 12 42 18v11c0 8-8 13-14 16-6-3-14-8-14-16V18Z"/><path d="m22 28 4 5 9-11"/>',
        "code": '<path d="m23 17-10 10 10 10m10-20 10 10-10 10m-3-23-4 26"/>',
    }
    b=f'<rect x="1" y="1" width="236" height="52" rx="13" fill="url(#bg)" stroke="{accent}" stroke-opacity=".52"/><rect x="8" y="8" width="40" height="38" rx="9" fill="{BG}" opacity=".75"/>'
    b+=f'<g stroke="{accent}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none">{icons[icon]}</g>'
    b+=text(58,34,label,22,WHITE,"title")
    b+=f'<path d="m215 21 6 6-6 6" fill="none" stroke="{accent}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
    return b

def main():
    save("obsidiana-hero.svg",1120,285,"Miguel-acr",hero(),("title",))
    save("obsidiana-hero-mobile.svg",720,285,"Miguel-acr",hero(720),("title",))
    save("obsidiana-divider.svg",1120,28,"Separador animado",divider())
    save("obsidiana-escena.svg",1120,374,"Sung Jinwoo y su ejército de sombras",scene(),(),".ember{animation:embers 7s ease-in-out infinite}@keyframes embers{0%,100%{opacity:.18;transform:translateY(8px)}50%{opacity:1;transform:translateY(-18px)}}")
    for slug,label,icon,color in [
        ("repos","Repositorios","folder",ICE),
        ("securevault","SecureVault","shield",VIOLET),
        ("programacion","Programación","code","#8D93A0"),
    ]:
        save(f"obsidiana-{slug}.svg",238,54,label,nav_button(label,icon,color),("title",))

if __name__=="__main__":
    main()
