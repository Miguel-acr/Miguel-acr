#!/usr/bin/env python3
"""Genera los recursos visuales autocontenidos del perfil."""
from base64 import b64encode
from html import escape
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets"
BG, BLUE, VIOLET, ICE, WHITE = "#04040E", "#111A35", "#A78BFA", "#7DD3FC", "#F8FAFC"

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
.orbit{transform-origin:center;transform-box:fill-box;animation:rotate 38s linear infinite}
.reverse{transform-origin:center;transform-box:fill-box;animation:rotate 28s linear infinite reverse}
.float{animation:float 7s ease-in-out infinite}
.flicker{animation:pulse 7s ease-in-out infinite}
@keyframes pulse{0%,100%{opacity:.45}50%{opacity:1}}
@keyframes signal{to{stroke-dashoffset:-280}}
@keyframes rotate{to{transform:rotate(360deg)}}
@keyframes float{0%,100%{transform:translateY(0)}50%{transform:translateY(-8px)}}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}
"""
DEFS = f"""
<radialGradient id="bg" cx="67%" cy="43%" r="78%"><stop stop-color="#20154B"/><stop offset=".58" stop-color="#10132A"/><stop offset="1" stop-color="{BG}"/></radialGradient>
<radialGradient id="aura"><stop stop-color="#8B5CF6" stop-opacity=".28"/><stop offset=".5" stop-color="#6366F1" stop-opacity=".12"/><stop offset="1" stop-color="#04040E" stop-opacity="0"/></radialGradient>
<linearGradient id="edge"><stop stop-color="{ICE}" stop-opacity=".75"/><stop offset=".5" stop-color="{VIOLET}" stop-opacity=".35"/><stop offset="1" stop-color="#5B21B6" stop-opacity=".75"/></linearGradient>
<linearGradient id="trace"><stop stop-color="#6366F1" stop-opacity="0"/><stop offset=".3" stop-color="{ICE}"/><stop offset=".65" stop-color="{VIOLET}"/><stop offset="1" stop-color="#6366F1" stop-opacity="0"/></linearGradient>
<pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse"><path d="M28 0H0V28" fill="none" stroke="{ICE}" stroke-opacity=".055"/><circle cx="0" cy="0" r="1" fill="{VIOLET}" opacity=".16"/></pattern>
<filter id="glow" x="-35%" y="-35%" width="170%" height="170%"><feGaussianBlur stdDeviation="3"/><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="14"/></filter>
"""

def text(x,y,value,size=18,color=WHITE,cls="mono",extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" class="{cls}" {extra}>{escape(value)}</text>'

def panel(w,h):
    return f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="25" fill="url(#bg)" stroke="url(#edge)" stroke-width="1.4"/><rect x="2" y="2" width="{w-4}" height="{h-4}" rx="24" fill="url(#grid)"/>'

def save(name,w,h,title,body,fonts=(),css=""):
    style="".join(FONTS[f] for f in fonts)+CSS+css
    (ASSETS/name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title"><title id="title">{escape(title)}</title><defs>{DEFS}<style>{style}</style></defs>{body}</svg>\n')

def crest(x,y,scale=1):
    return f'''<g transform="translate({x} {y}) scale({scale})">
    <circle r="100" fill="url(#aura)"/>
    <circle r="72" fill="#080916" stroke="#8B5CF6" stroke-opacity=".45"/>
    <circle class="orbit" r="83" fill="none" stroke="{ICE}" stroke-width="1.5" stroke-dasharray="4 13 25 8" opacity=".64"/>
    <circle class="reverse" r="60" fill="none" stroke="{VIOLET}" stroke-width="2" stroke-dasharray="36 22 7 18" opacity=".8"/>
    <path d="M0 -48 31 -4 0 48 -31 -4Z M0 -48V48 M-31 -4 31 -4" fill="none" stroke="{VIOLET}" stroke-width="2" filter="url(#glow)"/>
    <path d="M0 -25 15 0 0 25 -15 0Z" fill="{ICE}" opacity=".65" class="pulse"/>
    <circle cx="0" cy="-83" r="4" fill="{ICE}" class="pulse"/>
    </g>'''

def embedded_image(filename, x, y, width, height):
    data=b64encode((ASSETS/filename).read_bytes()).decode()
    return f'<image x="{x}" y="{y}" width="{width}" height="{height}" href="data:image/webp;base64,{data}" preserveAspectRatio="xMidYMid slice"/>'

def hero(w=1120,h=285):
    mobile=w<900
    art_width=225 if mobile else 312
    x=art_width+24 if mobile else art_width+36
    title_size=57 if mobile else 77
    intro_size=25 if mobile else 30
    b=panel(w,h)
    b+=f'<clipPath id="hero-clip"><rect x="2" y="2" width="{w-4}" height="{h-4}" rx="24"/></clipPath><linearGradient id="art-fade" x1="0" y1="0" x2="1" y2="0"><stop stop-color="#101126" stop-opacity="0"/><stop offset="1" stop-color="#101126"/></linearGradient>'
    b+='<g clip-path="url(#hero-clip)">'+embedded_image("sombras-avatar.webp",2,2,art_width,h-4)
    b+=f'<rect x="{art_width-76}" y="2" width="78" height="{h-4}" fill="url(#art-fade)"/>'
    b+=f'<path d="M{art_width+10} 19H{w-25}V{h-19}H{art_width+10}" fill="none" stroke="{VIOLET}" stroke-opacity=".16"/>'
    if not mobile:
        b+=crest(w-130,142,.88)
        b+=f'<path d="M{w-252} 27l28 26h70l32 25h95M{w-252} 258l28-26h70l32-25h95" fill="none" stroke="{VIOLET}" opacity=".30" stroke-width="1.5"/>'
    else:
        b+=crest(w-54,54,.32)
    b+=f'<path d="M{x} 222H{w-42}" stroke="{VIOLET}" stroke-opacity=".3"/><path class="signal" d="M{x} 222H{w-42}" fill="none" stroke="url(#trace)" stroke-width="2.5" filter="url(#glow)"/>'
    b+=text(x,122 if mobile else 126,"Miguel-acr",title_size,WHITE,"title")
    b+=text(x+2,170 if mobile else 176,"Bienvenido",intro_size,VIOLET,"title")
    b+=f'<path d="M{x+2} 191h46" stroke="{ICE}" stroke-width="2.5" stroke-linecap="round" class="pulse"/>'
    for i in range(9):
        px=x+((i*109)%max(1,w-x-45));py=25+(i*67)%240
        if 80<py<185 and px<x+350:continue
        b+=f'<circle cx="{px}" cy="{py}" r="{1.1+i%2}" fill="{ICE if i%3==0 else VIOLET}" class="flicker" style="animation-delay:-{i*.6}s"/>'
    b+='</g>'
    return b

def divider():
    path="M5 14H245l28-8h145l25 8h234l25 8h145l28-8h240"
    b=f'<path d="{path}" fill="none" stroke="#5B4B87" stroke-width="1.2"/><path d="{path}" class="signal" fill="none" stroke="url(#trace)" stroke-width="2.4"/>'
    b+=f'<g transform="translate(560 14)"><path d="M0 -8 8 0 0 8 -8 0Z" fill="{BG}" stroke="{VIOLET}" stroke-width="1.6"/><circle r="2.5" fill="{ICE}" class="pulse"/></g>'
    for x,y in ((273,6),(847,22)):
        b+=f'<circle cx="{x}" cy="{y}" r="3" fill="{VIOLET}" class="pulse" filter="url(#glow)"/>'
    return b

def scene():
    w,h=1120,374
    b=panel(w,h)
    b+=f'<clipPath id="scene-clip"><rect x="2" y="2" width="{w-4}" height="{h-4}" rx="24"/></clipPath><linearGradient id="vignette" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#04040E" stop-opacity=".26"/><stop offset=".32" stop-color="#04040E" stop-opacity="0"/><stop offset=".74" stop-color="#04040E" stop-opacity="0"/><stop offset="1" stop-color="#04040E" stop-opacity=".45"/></linearGradient>'
    b+='<g clip-path="url(#scene-clip)">'+embedded_image("ejercito-sombras.webp",2,2,w-4,h-4)
    b+=f'<rect x="2" y="2" width="{w-4}" height="{h-4}" fill="url(#vignette)"/>'
    for i in range(32):
        x=32+(i*137)%1056;y=24+(i*71)%326
        color=ICE if i%4==0 else VIOLET
        b+=f'<g class="ember" style="animation-delay:-{i*.19:.2f}s"><circle cx="{x}" cy="{y}" r="{1.1+(i%3)*.65}" fill="{color}" opacity=".72" filter="url(#glow)"/></g>'
    for x,mirror in ((25,1),(1095,-1)):
        b+=f'<g transform="translate({x} 26) scale({mirror} 1)" fill="none" stroke="{ICE}" stroke-opacity=".66"><path d="M0 62V0h90M0 18h120"/><path d="M0 295v26h90"/><circle cx="90" cy="0" r="3" fill="{VIOLET}" class="pulse"/></g>'
    b+=f'<path d="M34 352H295l26-11h478l26 11h261" stroke="{VIOLET}" stroke-opacity=".38" fill="none"/><path class="signal" d="M34 352H295l26-11h478l26 11h261" stroke="url(#trace)" stroke-width="2.5" fill="none"/>'
    b+='</g><rect x="1.5" y="1.5" width="1117" height="371" rx="24" fill="none" stroke="url(#edge)" stroke-width="1.5"/>'
    return b

def main():
    save("compacto-hero.svg",1120,285,"Miguel-acr",hero(),("title",))
    save("compacto-hero-mobile.svg",720,285,"Miguel-acr",hero(720),("title",))
    save("compacto-divider.svg",1120,28,"Separador animado",divider())
    save("compacto-escena.svg",1120,374,"Sung Jinwoo y su ejército de sombras",scene(),(),".ember{animation:embers 7s ease-in-out infinite}@keyframes embers{0%,100%{opacity:.3;transform:translateY(8px)}50%{opacity:1;transform:translateY(-14px)}}")
    button=panel(238,54)+f'<path d="M16 17h13l4 5h13v20H16Z" fill="none" stroke="{ICE}" stroke-width="2.2" stroke-linejoin="round"/>'+text(56,35,"Repositorios",23,WHITE,"title")+f'<path d="m211 20 7 7-7 7" fill="none" stroke="{VIOLET}" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"/>'
    save("compacto-repos.svg",238,54,"Repositorios",button,("title",))

if __name__=="__main__":
    main()
