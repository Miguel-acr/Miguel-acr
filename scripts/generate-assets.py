#!/usr/bin/env python3
"""Build the self-contained visual system. Only Python standard library required."""
from pathlib import Path
from base64 import b64encode
from html import escape
import re

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
BG, SURFACE, BLUE, CYAN, PURPLE, ORANGE, LIME, WHITE, MUTED = (
    "#020617", "#0F172A", "#172554", "#7DD3FC", "#C4B5FD", "#F97316", "#A3E635", "#F8FAFC", "#94A3B8"
)

def font(family, filename, weight=400):
    data = b64encode((ASSETS / "fonts" / filename).read_bytes()).decode()
    return f"@font-face{{font-family:'{family}';font-weight:{weight};src:url(data:font/woff2;base64,{data}) format('woff2')}}"

FONTS = {
    "title": font("Space Grotesk", "space-grotesk-700.woff2", 700),
    "mono": font("JetBrains Mono", "jetbrains-mono-400.woff2"),
    "body": font("Inter", "inter-400.woff2"),
    "typing": font("Fira Code", "fira-code-400.woff2"),
}
BASE_CSS = """
.title{font-family:'Space Grotesk',Arial,sans-serif;font-weight:700}
.mono{font-family:'JetBrains Mono',Consolas,monospace}
.body{font-family:Inter,Arial,sans-serif}
.typing{font-family:'Fira Code',Consolas,monospace}
.pulse{animation:pulse 3.6s ease-in-out infinite}
.dash{stroke-dasharray:8 22;animation:dash 12s linear infinite}
.scan{animation:scan 8s ease-in-out infinite}
.cursor{animation:pulse 1.8s ease-in-out infinite}
@keyframes pulse{0%,100%{opacity:.45}50%{opacity:1}}
@keyframes dash{to{stroke-dashoffset:-300}}
@keyframes scan{0%,100%{transform:translateY(-120px);opacity:0}50%{transform:translateY(340px);opacity:.18}}
@media(prefers-reduced-motion:reduce){*{animation:none!important}.scan{display:none}}
"""
DEFS = f"""
<radialGradient id="surface" cx="75%" cy="0%" r="110%"><stop stop-color="{BLUE}"/><stop offset=".65" stop-color="{SURFACE}"/><stop offset="1" stop-color="{BG}"/></radialGradient>
<linearGradient id="signal"><stop stop-color="{CYAN}"/><stop offset=".5" stop-color="{PURPLE}"/><stop offset=".8" stop-color="{ORANGE}"/><stop offset="1" stop-color="{LIME}"/></linearGradient>
<pattern id="grid" width="30" height="30" patternUnits="userSpaceOnUse"><path d="M30 0H0V30" fill="none" stroke="{CYAN}" stroke-opacity=".055"/><circle cx="0" cy="0" r="1.1" fill="{CYAN}" opacity=".12"/></pattern>
<filter id="glow" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="3"/><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>
"""
def text(x,y,value,size=18,color=WHITE,cls="body",extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" class="{cls}" {extra}>{escape(str(value))}</text>'

def panel(w,h,accent=CYAN, radius=20):
    return f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{radius}" fill="url(#surface)" stroke="{accent}" stroke-opacity=".38"/><rect x="2" y="2" width="{w-4}" height="{h-4}" rx="{radius-1}" fill="url(#grid)"/>'

def save(name,w,h,title,body,fonts=("title","mono","body"),css=""):
    path=ASSETS / name
    path.parent.mkdir(parents=True,exist_ok=True)
    style = "".join(FONTS[f] for f in fonts)+BASE_CSS+css
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title"><title id="title">{escape(title)}</title><defs>{DEFS}<style>{style}</style></defs>{body}</svg>\n')

def icon(kind,x,y,color=CYAN,scale=1):
    paths={
      "code":'<path d="m17 11-10 13 10 13m14-26 10 13-10 13m-4-31-6 36"/>',
      "server":'<rect x="7" y="8" width="34" height="13" rx="3"/><rect x="7" y="27" width="34" height="13" rx="3"/><path d="M13 14h2m-2 20h2m10-20h10m-10 20h10"/>',
      "mobile":'<rect x="13" y="4" width="22" height="40" rx="5"/><path d="M20 9h8m-7 29h6"/>',
      "data":'<ellipse cx="24" cy="10" rx="17" ry="6"/><path d="M7 10v27c0 8 34 8 34 0V10M7 23c0 8 34 8 34 0"/>',
      "cloud":'<path d="M13 36a10 10 0 0 1-2-20 13 13 0 0 1 25 3 9 9 0 0 1 0 17Z"/><path d="M19 28h10m-5-5v10"/>',
      "tools":'<path d="m11 38 18-18a10 10 0 0 0 11-12l-7 7-5-5 7-7a10 10 0 0 0-12 11L5 32a4 4 0 0 0 6 6Z"/>',
      "repo":'<rect x="9" y="5" width="31" height="37" rx="4"/><path d="M15 5v37m8-28h11m-11 7h11"/>',
      "star":'<path d="m24 5 6 12 14 2-10 10 2 14-12-7-12 7 2-14L4 19l14-2Z"/>',
      "arrow":'<path d="M10 38 38 10M16 10h22v22"/>',
    }
    return f'<g transform="translate({x} {y}) scale({scale})" stroke="{color}" stroke-width="2.4" fill="none" stroke-linejoin="round" stroke-linecap="round">{paths[kind]}</g>'

def build():
    route="M24 298H152l22-22h205l20 20h213l28-28h180l29 29h241"
    hero=panel(1120,350)+f'<clipPath id="clip"><rect x="2" y="2" width="1116" height="346" rx="19"/></clipPath><g clip-path="url(#clip)"><rect class="scan" x="0" y="0" width="1120" height="45" fill="{CYAN}" opacity=".08"/></g>'
    hero+=f'<path d="{route}" fill="none" stroke="{CYAN}" opacity=".22" stroke-width="2"/><path class="dash" d="{route}" fill="none" stroke="url(#signal)" stroke-width="3" filter="url(#glow)"/>'
    for x,y,c in [(174,276,CYAN),(399,296,PURPLE),(640,268,ORANGE),(849,297,LIME)]:
        hero+=f'<circle cx="{x}" cy="{y}" r="5" fill="{c}" class="pulse"/>'
    hero+=text(48,57,"~/profile",19,CYAN,"mono")+text(48,135,"Miguel-acr",80,WHITE,"title")+text(50,181,"MULTIPLATFORM SOFTWARE DEVELOPMENT",23,PURPLE,"mono")
    hero+=text(50,226,"Building web applications and exploring security.",25,WHITE)+text(50,258,"Information Technology Engineering",21,MUTED)
    hero+=f'<g transform="translate(865 55)"><rect width="200" height="151" rx="20" fill="{BG}" stroke="{CYAN}" stroke-opacity=".36"/><path d="M24 75h32l12-27 22 61 20-45 12 11h54" fill="none" stroke="{CYAN}" stroke-width="3" stroke-linejoin="round" filter="url(#glow)"/><circle cx="176" cy="75" r="4" fill="{LIME}" class="pulse"/>{text(100,129,"DEV SIGNAL",15,MUTED,"mono",'text-anchor="middle"')}</g>'
    hero+=text(48,327,"WEB  /  DATA  /  SECURITY",15,MUTED,"mono")+text(1070,327,"MIGUEL / ACR",15,CYAN,"mono",'text-anchor="end"')
    save("hero.svg",1120,350,"Miguel-acr — multiplatform software development. Information Technology Engineering.",hero)
    mobile=panel(720,350)+text(34,48,"~/profile",25,CYAN,"mono")+text(34,125,"Miguel-acr",72,WHITE,"title")
    mobile+=text(36,170,"MULTIPLATFORM SOFTWARE",27,PURPLE,"mono")+text(36,203,"DEVELOPMENT",27,PURPLE,"mono")
    mobile+=text(36,245,"Building secure web applications.",28,WHITE)+text(36,282,"Information Technology Engineering",27,MUTED)
    mobile+=f'<path d="M35 320h180l20-12h190l20 12h240" fill="none" stroke="{CYAN}" opacity=".25"/><path class="dash" d="M35 320h180l20-12h190l20 12h240" stroke="url(#signal)" stroke-width="3" fill="none"/><circle cx="235" cy="308" r="5" fill="{LIME}" class="pulse"/>'
    save("hero-mobile.svg",720,350,"Miguel-acr — Multiplatform Software Development",mobile)
    divider='<path d="M4 24H250l22-12h157l20 12h222l20 12h157l22-12h246" fill="none" stroke="#64748b" stroke-opacity=".6"/><path class="dash" d="M4 24H250l22-12h157l20 12h222l20 12h157l22-12h246" fill="none" stroke="url(#signal)" stroke-width="2.6"/>'
    for x,y,c in [(272,12,CYAN),(560,24,PURPLE),(848,36,ORANGE)]:
        divider+=f'<circle cx="{x}" cy="{y}" r="4" fill="{c}" class="pulse"/><circle cx="{x}" cy="{y}" r="8" fill="none" stroke="{c}" opacity=".35"/>'
    save("divider.svg",1120,48,"Circuit divider",divider,())
    phrases=["Building practical software across platforms.","Exploring data and application security.","Turning ideas into working applications."]
    typing=text(24,44,">",27,PURPLE,"typing")
    css=""
    for i,phrase in enumerate(phrases):
        css+=f".line{i}{{animation:line{i} 15s steps(1,end) infinite}}@keyframes line{i}{{0%,100%{{opacity:{int(i==0)}}}{''.join(f'{j*100/3:.3f}%{{opacity:{int(j==i)}}}' for j in range(3))}}}"
        css+=f".reveal{i}{{animation:reveal 5s steps({len(phrase)},end) infinite}}"
        typing+=f'<clipPath id="type{i}"><rect class="reveal{i}" x="60" y="0" width="1040" height="72"/></clipPath><g class="line{i}" opacity="{int(i==0)}" clip-path="url(#type{i})">{text(60,44,phrase,26,CYAN,"typing")}</g>'
    css+="@keyframes reveal{0%{width:0}65%,100%{width:1040px}}@media(prefers-reduced-motion:reduce){.line0{opacity:1}.line1,.line2{opacity:0}}"
    # A solid backing keeps text legible in both GitHub color schemes.
    save("typing.svg",1120,70,"Building practical software across platforms. Exploring data and application security. Turning ideas into working applications.",panel(1120,70)+typing,("typing",),css)
    mobile_typing=panel(720,76)+text(18,48,">",27,PURPLE,"typing")
    short=["Building across platforms.","Exploring application security.","Turning ideas into applications."]
    mobile_css=""
    for i,phrase in enumerate(short):
        mobile_css+=f".line{i}{{animation:line{i} 15s steps(1,end) infinite}}@keyframes line{i}{{0%,100%{{opacity:{int(i==0)}}}{''.join(f'{j*100/3:.3f}%{{opacity:{int(j==i)}}}' for j in range(3))}}}"
        mobile_typing+=f'<clipPath id="mt{i}"><rect class="reveal" x="51" width="650" height="76"/></clipPath><g class="line{i}" opacity="{int(i==0)}" clip-path="url(#mt{i})">{text(51,48,phrase,28,CYAN,"typing")}</g>'
    mobile_css+=".reveal{animation:mobileReveal 5s steps(32,end) infinite}@keyframes mobileReveal{0%{width:0}65%,100%{width:650px}}@media(prefers-reduced-motion:reduce){.line0{opacity:1}.line1,.line2{opacity:0}}"
    save("typing-mobile.svg",720,76,"Building across platforms. Exploring application security. Turning ideas into applications.",mobile_typing,("typing",),mobile_css)
    about=panel(1120,382)
    about+=f'<rect x="2" y="2" width="1116" height="56" rx="19" fill="{SURFACE}"/><path d="M2 58H1118" stroke="{CYAN}" stroke-opacity=".2"/>'
    for i,c in enumerate([ORANGE,"#FACC15",LIME]):
        about+=f'<circle cx="{30+i*22}" cy="30" r="6" fill="{c}"/>'
    about+=f'<rect x="114" y="12" width="220" height="46" rx="8" fill="{BG}"/>'+text(132,40,"TS",18,CYAN,"mono")+text(175,40,"developer.ts",20,WHITE,"mono")+text(1092,35,"PROFILE / SOURCE",15,MUTED,"mono",'text-anchor="end"')
    lines=[
     [("const ",PURPLE),("developer",CYAN),(" = {",WHITE)],
     [("  handle",MUTED),(': "Miguel-acr",',LIME)],
     [("  education",MUTED),(': "Information Technology Engineering",',LIME)],
     [("  program",MUTED),(': "Multiplatform Software Development",',LIME)],
     [("  focus",MUTED),(': ["Web development", "Security"],',LIME)],
     [("  practice",MUTED),(': ["Python", "JavaScript", "SQL"],',LIME)],
     [("  environment",MUTED),(': ["Docker", "Git", "npm"]',LIME)],
     [("};",WHITE)]
    ]
    for i,line in enumerate(lines):
        y=92+i*35
        about+=text(30,y,str(i+1).rjust(2),20,"#64748B","mono")
        about+=f'<text x="88" y="{y}" class="mono" font-size="23" xml:space="preserve">'+''.join(f'<tspan fill="{color}">{escape(value)}</tspan>' for value,color in line)+'</text>'
    about+=f'<rect x="130" y="320" width="12" height="23" rx="2" fill="{CYAN}" class="cursor"/><path d="M2 350H1118" stroke="{CYAN}" stroke-opacity=".18"/>'+text(30,372,"UTF-8  ·  TypeScript",15,MUTED,"mono")+text(1090,372,"Miguel-acr",15,CYAN,"mono",'text-anchor="end"')
    save("about.svg",1120,382,"Developer profile: Information Technology Engineering, Multiplatform Software Development; web development and application security.",about)
    compact=panel(660,520)+f'<path d="M0 58H660" stroke="{CYAN}" opacity=".2"/>'
    for i,c in enumerate([ORANGE,"#FACC15",LIME]):
        compact+=f'<circle cx="{24+i*20}" cy="28" r="5" fill="{c}"/>'
    compact+=text(100,36,"developer.ts",25,WHITE,"mono")
    mobile_lines=[
      ("const developer = {",PURPLE), ('  handle: "Miguel-acr",',LIME),
      ("  education:",MUTED), ('    "Information Technology',LIME), ('     Engineering",',LIME),
      ("  program:",MUTED), ('    "Multiplatform Software',LIME), ('     Development",',LIME),
      ('  focus: ["Web development",',CYAN), ('    "Security"],',CYAN),
      ('  practice: ["Python",',WHITE), ('    "JavaScript", "SQL"]',WHITE), ("};",PURPLE)]
    for i,(line,color) in enumerate(mobile_lines):
        y=87+i*32
        compact+=text(20,y,i+1,20,"#64748B","mono")+text(64,y,line,25,color,"mono",'xml:space="preserve"')
    save("about-mobile.svg",660,520,"Developer profile — web development and application security",compact,("mono",))
    stacks=[
      ("frontend","Frontend Development","code",CYAN,["HTML · CSS","JavaScript","Tailwind CSS"]),
      ("backend","Backend Development","server",PURPLE,["Python","Django","Django templates"]),
      ("databases","Databases","data",ORANGE,["PostgreSQL","SQL","Django ORM"]),
      ("cloud","DevOps & Tools","cloud",LIME,["Docker · Compose","Node.js · npm","Git · GitHub"]),
    ]
    logos = {
        "frontend": ["html5", "javascript", "tailwindcss"],
        "backend": ["python", "django", "django"],
        "databases": ["postgresql", "postgresql", "django"],
        "cloud": ["docker", "nodedotjs", "git"],
    }
    for slug,title,kind,color,items in stacks:
        b=panel(540,208,color)+f'<rect x="20" y="20" width="58" height="58" rx="13" fill="{BG}" stroke="{color}" stroke-opacity=".45"/>'+icon(kind,25,25,color,1)
        b+=text(94,54,title,30,WHITE,"title")+f'<path d="M24 88H516" stroke="{color}" stroke-opacity=".22"/>'
        for i,item in enumerate(items):
            y=121+i*30
            logo_name = logos[slug][i]
            if logo_name:
                logo = (ASSETS / "icons" / (logo_name+".svg")).read_text()
                path = re.search(r'<path[^>]+d="([^"]+)"',logo)[1]
                b+=f'<g transform="translate(26 {y-21}) scale(.8)" fill="{color}"><path d="{path}"/></g>'
            else:
                b+=icon("code",25,y-23,color,.45)
            b+=text(56,y,item,24,MUTED,"mono")
        save(f"cards/{slug}.svg",540,208,title+": "+", ".join(items),b,("title","mono"))
    projects=[
      ("securevault","SecureVault","data",CYAN,["Django app for synthetic confidential","records, access controls and auditing."],["Python / Django / PostgreSQL","Tailwind CSS / Docker"]),
    ]
    for slug,title,kind,color,description,tech in projects:
        b=panel(540,260,color)+f'<rect x="22" y="22" width="54" height="54" rx="12" fill="{BG}" stroke="{color}" stroke-opacity=".45"/>'+icon(kind,27,27,color,.9)
        b+=text(91,57,title,31,WHITE,"title")+icon("arrow",482,27,color,.64)
        for i,line in enumerate(description): b+=text(24,110+i*30,line,23,WHITE)
        b+=f'<path d="M24 156H516" stroke="{color}" stroke-opacity=".22"/>'
        for i,line in enumerate(tech): b+=text(24,192+i*30,line,22,color,"mono")
        b+=text(516,245,"VIEW REPOSITORY",15,MUTED,"mono",'text-anchor="end"')
        save(f"projects/{slug}.svg",540,260,title+": "+" ".join(description)+"; "+", ".join(tech),b)
    for slug,label,kind,color in [("repositories","Repositories","repo",CYAN),("projects","Featured Projects","star",PURPLE),("tech","Tech Stack","code",LIME)]:
        w=244 if slug=="projects" else 204
        b=panel(w,54,color,12)+icon(kind,10,10,color,.7)+text(53,35,label,19,WHITE,"title")
        save(f"icons/{slug}.svg",w,54,label,b,("title",))
    footer=panel(1120,110)+text(28,44,"miguel / acr",36,WHITE,"title")+text(30,78,"DESIGN · BUILD · ITERATE",20,MUTED,"mono")+text(1090,64,"< / >  Miguel-acr",36,CYAN,"mono",'text-anchor="end"')
    save("footer.svg",1120,110,"Digital signature — Miguel-acr",footer,("title","mono"))

if __name__=="__main__":
    build()
