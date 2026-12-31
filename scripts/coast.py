"""Generate self-contained, theme-aware coastal SVGs. Run with python scripts/coast.py."""
from math import sin, cos, pi
from pathlib import Path
from random import Random
import re

assets = Path(__file__).resolve().parents[1] / "assets"
theme = (assets / "css/harbour.css").read_text().splitlines()
keys = "sky horizon sun water far trees shore rocks house shade lamp trim sail hull reflection".split()
def palette(line):
    return {k:v for k,v in re.findall(r'--(\w+):(#[0-9a-f]+)',line) if k in keys}

def save(name,art,h=360):
    css = ''
    for line,mode in zip(theme,['day','dawn','dusk','night']):
        selector = '.scene' if mode=='day' else '#'+mode+':target ~ .scene'
        css+=selector+'{'+''.join('--'+k+':'+v+';' for k,v in palette(line).items())+'}\n'
    s=f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 {h}">
<style>
{css}.stars{{display:none}}
#night:target ~ .scene .stars{{display:inline}}
#night:target ~ .scene .sun{{display:none}}
#dusk:target ~ .scene .sun{{transform:translateY(60px)}}
#dawn:target ~ .scene .sun{{transform:translateY(40px)}}
</style>
<g id="night"/><g id="dawn"/><g id="dusk"/>
<g class="scene">
<defs>
<linearGradient id="skyline" x2="0" y2="1">
 <stop stop-color="@sky"/><stop offset="1" stop-color="@horizon"/>
</linearGradient>
<linearGradient id="sea" x2="0" y2="1">
 <stop stop-color="@water"/><stop offset="1" stop-color="@shore"/>
</linearGradient>
</defs>
{art}
</g></svg>
"""
    (assets/'images'/f'{name}.svg').write_text(re.sub(r'@(\w+)',r'var(--\1)',s))

def path(d,c,attr=''):
    return f'<path fill="{c}" d="{d}" {attr}/>\n'
def line(d,c,w=1,attr=''):
    return path(d,'none',f'stroke="{c}" stroke-width="{w}" '+attr)
def circle(x,y,r,c,attr=''):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" {attr}/>\n'
def group(s,x=0,y=0,z=1,angle=0):
    return f'<g transform="translate({x} {y}) rotate({angle}) scale({z})">\n{s}</g>\n'
def pine(x,y,z):
    return f'M{x} {y}l{z//5} -{z} {z//5} {z}Z'
def island(x,y,w,h,c,seed,trees=True):
    r=Random(seed)
    pts=''
    tops=''
    for i in range(w//3+1):
        a=i/(w//3)
        v=int(h*sin(pi*a)**.62*(.86+.078*sin(14*a)+.06*sin(38*a))+r.random()*3)
        pts+=f'{x+i*3},{y-v} '
        if trees and v>h*.55 and r.random()<.58:
            tops+=pine(x+i*3,y-v+5,r.randrange(10,32))
    return path('M'+pts+'Z'+tops,c)
def water(y,h,x,seed=3):
    r=Random(seed)
    s=path(f'M0 {y}H640V{h}H0Z','url(#sea)')
    for colour,alpha,num in [('@sail',.32,120),('@shore',.28,95),('@sun',.65,60)]:
        d=''
        for i in range(num):
            a=r.randrange(y,h)
            b=x+int(r.gauss(0,20+(a-y)/6))-17 if colour=='@sun' else r.randrange(-30,640)
            d+=f'M{b} {a}h{r.randrange(3,47)}'
        s+=line(d,colour,1.6,f'opacity="{alpha}"')
    return s
def view(y,x,sy,r,h=360):
    sky=path(f'M0 0H640V{y+2}H0Z','url(#skyline)')
    rng=Random(x)
    stars=''.join(f'M{rng.randrange(640)} {rng.randrange(y)}h.2' for i in range(72))
    sky+=circle(x,sy,r,'@sun','class="sun"')
    sky+='<g class="stars">'+line(stars,'#fff4cf',1.8,'stroke-linecap="round"')+circle(x,sy,r*.46,'#fff2c9')+'</g>'
    sky+=path('M-28 79q97 -6 109 -11q54 -17 104 3l96 8ZM332 40q120 -18 135 -6l80 6Z','#fff','opacity=".19"')
    sky+=island(-76,y+2,550,39,'@far',1,False)+island(336,y+2,431,51,'@far',4,False)
    return sky+water(y,h,x)
def gulls(x,y,k=1):
    return group(line('M0 22q10 -3 17 4q5 -10 15 -10M42 8q9 0 14 6q6 -9 14 -8M67 39q6 -2 12 3q5 -8 12 -8','@rocks',2.2,'stroke-linecap="round"'),x,y,k)
def sail(x,y,k):
    s=path('M-43 -11H46L35 0H-30Z','@rocks')+line('M0 -10V-112','@rocks',2)+path('M-4 -105L-39 -16H-4ZM4 -86V-16H39Z','@sail')
    s+=line('M-25 6h50M-13 10h34M-23 15h39M-12 20h19','@sail',3,'opacity=".5"')
    return group(s,x,y,k)
def hut(x,y,k):
    s=path('M0 0V-49L35 -75L70 -49V0Z','@house')+path('M70 0V-49H109V-6Z','@shade')
    s+=line(''.join(f'M{i} 0v-{int(48+min(i,70-i)*.7)}' for i in range(4,70,4)),'@shade',1,'opacity=".55"')
    s+=path('M35 -75L74 -76L113 -48H70Z','@rocks')
    s+=line('M-4 -47L35 -76L73 -47M1 -50V0M69 -50V0','@trim',3)
    s+=path('M8 0V-37H37V0','@shade','stroke="@trim" stroke-width="2"')
    for dx in [0,32]:
        s+=path('M46 -37h14v18H46Z','@lamp',f'transform="translate({dx} 0)" stroke="@trim" stroke-width="2"')
        s+=line(f'M{53+dx} -37v18m-7 -9h14','@trim',1.5)
    return group(s,x,y,k)
def bridge():
    s=view(274,435,121,78,492)+gulls(117,83,1.15)
    s+=island(-164,287,389,80,'@trees',2)+island(420,285,358,67,'@trees',4)
    s+=island(-180,326,342,80,'@shore',1,False)+island(513,309,285,52,'@shore',5,False)
    s+=path('M0 245L100 243L127 263L151 295L0 306ZM505 254L526 232L640 226V287L483 281Z','@shore')
    s+=hut(31,244,.79)+hut(545,230,.56)
    s+=line('M-5 252Q320 178 645 239','@rocks',3)
    s+=line(''.join('M%d %.1fv14'%(i,252-148*((i+5)/650)+135*((i+5)/650)**2) for i in range(0,640,12)),'@rocks',2)
    s+=path('M-5 264Q320 190 645 251V266Q320 205 -5 279Z','@rocks')
    s+=line('M-5 262Q320 188 645 249','@trim',3)
    for x in [125,487]:
        s+=path(f'M{x} 245h27l6 88h-38Z','@shore')+path(f'M{x} 245h8v88h-13Z','@rocks')
        s+=line(f'M{x-9} 338h52m-43 5h32m-40 7h30','@rocks',3,'opacity=".55"')
    s+=sail(351,374,.99)
    s+=island(-122,413,318,80,'@rocks',5,False)+island(425,465,423,97,'@shore',11,True)
    s+=path('M0 373l38 -12 54 28 79 15 79 51 115 38H0ZM372 495l84 -58 70 -13 38 -34 76 -14v120Z','@rocks')
    s+=path('M0 374l36 -14 54 25 84 19 76 51 -125 -44ZM450 443l82 -25 35 -30 73 -15v8L530 431Z','@trees')
    return s
save('architecture',bridge(),492)

def lifebuoy():
    s=view(212,154,124,65)+gulls(245,62,.85)
    s+=island(-120,232,302,49,'@trees',2)+island(406,224,377,65,'@trees',17)
    s+=hut(494,232,.61)+hut(566,232,.77)
    s+=line('M457 232H640','@rocks',6)+line('M506 234v16m27 -16v15m68 -15v13','@rocks',5)
    s+=sail(211,268,.74)
    s+=path('M0 317L640 272V360H0Z','@trees')
    s+=line('M0 324L640 276M0 350L640 289M159 361L640 306M410 361L640 325','@rocks',3)
    for x,y,z in [(598,297,.62),(393,349,1),(82,361,1.3)]:
        post=path('M-16 0V-97H16V0Z','@rocks')+path('M-16 0V-97H-7V0Z','@shore')
        post+='<ellipse cy="-97" rx="16" ry="5" fill="@trees"/>'
        s+=group(post,x,y,z)
    s+=line('M66 261Q221 344 392 246Q510 274 602 253','@trim',6)
    s+=path('M-16 360V80H16V360Z','@rocks','transform="translate(393 0)"')
    s+=line('M377 80h32M380 306v52','@trees',7)
    ring=line('M-75 -76Q0 -117 75 -76Q117 0 75 76Q0 117 -75 76Q-117 0 -75 -76Z','@sail',6)
    ring+=circle(0,0,81,'none','stroke="@shade" stroke-width="42"')
    ring+=circle(0,-3,81,'none','stroke="#d94a2e" stroke-width="40"')
    ring+=circle(0,-3,81,'none','stroke="@sail" stroke-width="40" stroke-dasharray="46 81.23" stroke-dashoffset="23"')
    ring+=circle(0,-3,94,'none','stroke="#fff5c3" opacity=".34" stroke-width="3"')
    ring+=line('M-75 -75L-44 -46M75 -75L44 -46M-75 75L-44 44M75 75L44 44','@sail',6,'stroke-linecap="round"')
    return s+group(ring,393,182,1,-11)
save('news-security',lifebuoy())

def chart():
    s=path('M0 0H640V360H0Z','url(#sea)')
    s+=line(''.join(f'M{x} 0v360' for x in range(0,641,40))+''.join(f'M0 {y}h640' for y in range(0,361,40)),'@sail',.75,'opacity=".22"')
    for x,y,z,a in [(6,19,1.68,-17),(497,334,1.54,174),(301,170,.62,-40),(195,333,.62,128),(604,60,.8,125),(139,230,.18,-17),(463,121,.26,-23),(350,15,.24,27)]:
        d='M-108 -53L-42 -76L-5 -54Q23 -69 52 -48L87 -48L79 -21L131 3L116 39L81 35L63 66L23 43L-14 58L-28 29L-94 32L-137 4L-87 -24Z'
        for scale in [1.32,1.16]:
            s+=group(line(d,'@sail',1,'opacity=".4"'),x,y,z*scale,a)
        land=path(d,'@horizon')+path(d,'@trees','transform="scale(.92)"')+path('M-82 -37L-47 -50L7 -17L33 -30L67 -15L95 20L47 14L19 34L-8 10L-66 16Z','@shore')
        s+=group(land,x,y,z,a)
    s+=line('M51 280Q160 306 199 183T387 84T464 202T610 198','@sail',3.6,'stroke-dasharray="9 8" stroke-linecap="round"')
    for x,y in [(51,280),(199,183),(387,84),(464,202),(610,198)]:
        s+=circle(x,y,13,'@rocks')+circle(x,y,9,'@sail')+circle(x,y,5,'#c74726')
    boat=path('M-10 15Q-12 -4 0 -24Q12 -4 10 15L0 19Z','@sail')+path('M-5 9V-3H5V9Z','@house')
    return s+group(boat,266,86,1.1,65)
save('news-architecture',chart())

def harbour():
    s=view(210,257,131,75)+gulls(76,80)
    s+=island(-140,236,295,31,'@trees',3)+island(322,246,478,54,'@trees',7)
    s+=hut(390,251,.72)+hut(484,251,.95)+hut(598,251,.81)
    s+=line('M361 252H641','@rocks',6)+line(''.join(f'M{i} 254v14' for i in range(370,641,31)),'@rocks',4)
    s+=sail(197,269,1.25)+sail(288,247,.47)
    return s+island(-103,387,295,81,'@rocks',6,False)+island(467,383,317,72,'@shore',1,False)
save('news-default',harbour())

def tools():
    s=view(241,499,124,72,448)+gulls(351,62,.9)
    s+=island(-85,257,359,51,'@trees',2)+island(384,261,380,46,'@trees',9)
    s+=sail(486,317,.94)+sail(565,289,.37)
    s+=path('M0 337L640 369V448H0Z','@shore')+line('M0 367L640 391M0 414L640 421','@rocks',4)
    s+=path('M69 397L322 359L595 400L444 450H146Z','@horizon')
    s+=path('M358 372L444 399L412 418L470 448H543L578 401L436 381Z','@water')
    s+=line('M305 361L316 450M461 380L441 449','@far',2)
    s+=line('M359 442L427 397L535 412','@house',3,'stroke-dasharray="7 6"')
    compass=circle(0,-156,23,'none','stroke="@rocks" stroke-width="10"')
    compass+=circle(0,0,145,'@rocks')+circle(0,0,132,'@trim')+circle(0,0,125,'@sail')+circle(0,0,94,'none','stroke="@far" stroke-width="1.5"')
    for a in range(0,360,5):
        compass+=group(line('M0 -119v'+('17' if a%30==0 else '7'),'@rocks',3 if a%30==0 else 1.4),0,0,1,a)
    for a in [0,45,90,135]:
        compass+=group(path('M0 -90L13 0L0 90L-13 0Z','@far'),0,0,.68 if a%90 else 1,a)
    compass+=path('M0 -105L23 0H-23Z','#d54830')+path('M0 -105L0 0H-23Z','#a73525')+path('M0 105L23 0H-23Z','@rocks')+circle(0,0,13,'@sail')+circle(0,0,7,'@rocks')
    return s+group(compass,224,244,1.07,24)
save('compass',tools(),448)

# These icons also work on their own, without the site's stylesheet.
mark="""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img" aria-label="Rossolution">
<rect width="64" height="64" rx="14" fill="#133e47"/>
<path d="M14 46V14H33A11 11 0 0 1 33 36H24M33 36L47 50" fill="none" stroke="#fff8e4" stroke-width="7" stroke-linejoin="round"/>
<circle cx="51" cy="14" r="6" fill="#ffca91"/>
</svg>
"""
for filename in ('favicon','logo-mark'):
    (assets/'images'/f'{filename}.svg').write_text(mark)

# Use the actual E3 harbour illustration for the share card and legacy standalone URL.
scene=(assets.parent/'_includes/rosso.svg').read_text()
scene=re.sub(r'<g id="(stars|moon)".*?</g>', '', scene, flags=re.S)
for key,value in palette(theme[0]).items():
    scene=scene.replace('var(--'+key+')',value)
scene=scene.replace('class="sea"','xmlns="http://www.w3.org/2000/svg"')
(assets/'images/hero-network.svg').write_text(scene)
banner=scene[scene.index('<defs>'):scene.rindex('</svg>')]
card=f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">
<g transform="translate(-8 0) scale(.84)">{banner}</g>
<path d="M56 77H543Q633 77 633 167V553H56Z" fill="#fffdf6"/>
<g font-family="Arial,sans-serif" fill="#133e47">
<text x="110" y="173" font-size="40" font-weight="bold">rossolution.</text>
<text x="106" y="306" font-size="78" font-weight="bold">Helheten i</text>
<text x="106" y="398" font-size="78" font-weight="bold" fill="#14626a">er IT-miljö.</text>
<text x="110" y="488" font-size="24">Identitet · Säkerhet · Infrastruktur</text>
</g></svg>
'''
(assets/'images/og-image.svg').write_text(card)
