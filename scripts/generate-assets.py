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
    "mono": font("JetBrains Mono", "jetbrains-mono-400.woff2"),
    "typing": font("Fira Code", "fira-code-400.woff2"),
}
CSS = """
.title{font-family:'Space Grotesk',Arial,sans-serif;font-weight:700}
.mono{font-family:'JetBrains Mono',Consolas,monospace}
.typing{font-family:'Fira Code',Consolas,monospace}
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

def hero(w=1120,h=350):
    mobile=w<900
    b=panel(w,h)
    cx=w-168 if not mobile else w-110
    b+=f'<ellipse cx="{cx}" cy="{h/2}" rx="{w*.29}" ry="150" fill="url(#aura)"/>'
    route=f"M32 {h-55}H{w*.24:.0f}l24-24h{w*.23:.0f}l24 24H{w-31}"
    b+=f'<path d="{route}" fill="none" stroke="{VIOLET}" stroke-opacity=".28" stroke-width="1.5"/><path class="signal" d="{route}" stroke="url(#trace)" stroke-width="2.6" fill="none" filter="url(#glow)"/>'
    b+=f'<path d="M29 72V30h72 M{w-29} 72V30h-72 M29 {h-67}v37h72 M{w-29} {h-67}v37h-72" stroke="{ICE}" stroke-opacity=".28" fill="none"/>'
    b+=text(48,65,"~/sombras",21,ICE)
    b+=text(45,153,"Miguel-acr",83 if not mobile else 65,WHITE,"title")
    b+=text(48,207,"Bienvenido a mi espacio",30 if not mobile else 25,VIOLET,"title")
    b+=crest(cx,150,.85 if not mobile else .47)
    return b

def divider():
    path="M5 25H245l28-15h145l25 15h234l25 15h145l28-15h240"
    b=f'<path d="{path}" fill="none" stroke="#5B4B87" stroke-width="1.2"/><path d="{path}" class="signal" fill="none" stroke="url(#trace)" stroke-width="2.4"/>'
    b+=f'<g transform="translate(560 25)"><path d="M0 -12 12 0 0 12 -12 0Z" fill="{BG}" stroke="{VIOLET}" stroke-width="1.6"/><circle r="3.5" fill="{ICE}" class="pulse"/></g>'
    for x,y in ((273,10),(847,40)):
        b+=f'<circle cx="{x}" cy="{y}" r="3.8" fill="{VIOLET}" class="pulse" filter="url(#glow)"/>'
    return b

def portal():
    w,h=1120,392
    b=panel(w,h)+f'<ellipse cx="560" cy="186" rx="400" ry="185" fill="url(#aura)"/>'
    # Perspective ground plane with illuminated vanishing point.
    b+='<g fill="none" stroke="#8B5CF6" stroke-opacity=".14">'
    for x in range(-1200,2400,180):
        b+=f'<path d="M560 220L{x} 390"/>'
    for y in (225,232,243,260,284,318,360):
        b+=f'<path d="M12 {y}H1108"/>'
    b+='</g>'
    b+=f'<ellipse cx="560" cy="300" rx="195" ry="35" fill="#6D28D9" opacity=".21" filter="url(#soft)"/><ellipse cx="560" cy="305" rx="195" ry="35" stroke="{VIOLET}" stroke-opacity=".38" fill="none"/><ellipse cx="560" cy="305" rx="150" ry="24" stroke="{ICE}" stroke-opacity=".24" fill="none"/>'
    # Layered eclipse and ornamental rotating arcs.
    b+='<g transform="translate(560 178)">'
    b+=f'<circle r="133" fill="none" stroke="#6D28D9" stroke-width="17" opacity=".23" filter="url(#soft)"/><circle r="130" fill="none" stroke="{VIOLET}" stroke-width="2" opacity=".55"/><circle r="109" fill="#060611" stroke="#7C3AED" stroke-width="3" filter="url(#glow)"/>'
    b+=f'<circle class="orbit" r="143" stroke="{ICE}" stroke-opacity=".7" stroke-width="1.7" stroke-dasharray="2 8 35 14" fill="none"/><circle class="reverse" r="118" stroke="{VIOLET}" stroke-width="2.5" stroke-dasharray="55 50 12 20" fill="none" filter="url(#glow)"/>'
    b+=f'<g class="float"><path d="M0 -73 47 0 0 73 -47 0Z" fill="#141128" stroke="{VIOLET}" stroke-width="1.6"/><path d="M0 -73V73M-47 0H47M0 -42 28 0 0 42 -28 0Z" stroke="{ICE}" stroke-width="1.7" stroke-opacity=".65" fill="none"/><path d="M0 -20 13 0 0 20 -13 0Z" fill="{ICE}" class="pulse" filter="url(#glow)"/></g></g>'
    # Sparse particles and symmetrical technical framing.
    for i in range(30):
        x=70+((i*137)%980);y=33+((i*83)%305)
        if 410<x<710 and 45<y<310:continue
        c=ICE if i%3==0 else VIOLET
        b+=f'<circle cx="{x}" cy="{y}" r="{1.2+i%3*.7}" fill="{c}" opacity=".7" class="flicker" style="animation-delay:-{i%7}s"/>'
    for x,mirror in [(55,1),(1065,-1)]:
        b+=f'<g transform="translate({x} 80) scale({mirror} 1)" fill="none" stroke="{ICE}" stroke-opacity=".24"><path d="M0 0h100l26 26h66M0 230h100l26-26h66"/><path d="M0 17h65l25 25h78 M0 213h65l25-25h78" stroke="{VIOLET}" stroke-opacity=".35"/><circle cx="192" cy="26" r="4" fill="{VIOLET}"/><circle cx="192" cy="204" r="4" fill="{ICE}"/></g>'
    return b

def typing(w=1120):
    phrase="Entre sombras y código."
    b=panel(w,74)+text(27,48,">",28,VIOLET,"typing")
    b+=f'<clipPath id="letters"><rect class="reveal" x="65" width="{w-95}" height="74"/></clipPath><g clip-path="url(#letters)">{text(65,48,phrase,29,ICE,"typing")}</g><rect class="cursor" x="65" y="25" width="13" height="29" fill="{VIOLET}"/>'
    css=""".reveal{animation:typing 7s steps(23,end) infinite}.cursor{animation:caret 7s steps(23,end) infinite}@keyframes typing{0%{width:0}45%,100%{width:400px}}@keyframes caret{0%{transform:translateX(0)}45%,100%{transform:translateX(400px)}}@media(prefers-reduced-motion:reduce){.cursor{display:none}}"""
    return b,css

def main():
    save("sombras-hero.svg",1120,350,"Miguel-acr, entre sombras y código",hero(),("title","mono"))
    save("sombras-hero-mobile.svg",720,350,"Miguel-acr, entre sombras y código",hero(720),("title","mono"))
    save("sombras-divider.svg",1120,50,"Separador animado",divider())
    save("portal.svg",1120,392,"Portal de sombras con runas y partículas animadas",portal())
    b,css=typing()
    save("sombras-typing.svg",1120,74,"Entre sombras y código",b,("typing",),css)
    b,css=typing(720)
    save("sombras-typing-mobile.svg",720,74,"Entre sombras y código",b,("typing",),css)
    footer=panel(1120,100)+f'<path d="M28 50H390l32-16H480M1092 50H730l-32-16H640" fill="none" stroke="url(#trace)" stroke-width="2" class="signal"/>'+text(560,61,"Miguel-acr",34,WHITE,"title",'text-anchor="middle"')
    save("sombras-footer.svg",1120,100,"Firma visual de Miguel-acr",footer,("title",))

if __name__=="__main__":
    main()
