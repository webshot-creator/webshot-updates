"""WEBSHOT update graphic. Usage:
  python3 make_graphic.py GAME_HTML content.json OUT.png [scene]
GAME_HTML is the current game page (index.html of the Web Shot artifact). Needs Python Playwright with Chromium.
The scene is random when left out. The version number is read from the game.
The picture is always 1080x2340, one full Samsung S26 screen. Text grows or shrinks to fill it; if there is
too much even at the smallest readable size, the script stops and asks for shorter content."""
W,H=1080,2340
MAX_BYTES=8_000_000  # Discord allows 10 MB per file; even an uncompressed 1080x2340 picture is about 7.6 MB
import sys,json,re,random,base64,os,math
from html import escape
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__))
SCENES='hills sky sunset wood stone paper comb sea aurora grave synth space nebula horizon caldera sakura cathedral'.split()
RARITY={'Common':'#b9c2dd','Rare':'#6fd0ff','Epic':'#c77dff','Legendary':'#ffd35c','Godlike':'#ff6b7a'}
F=base64.b64encode(open(os.path.join(HERE,'font.woff2'),'rb').read()).decode()
JS="""(names)=>{const o={};const mk=(n,f,w=64,h=74)=>{const k=document.createElement('canvas');k.width=w;k.height=h;f(k.getContext('2d'));o[n]=k.toDataURL()};
const sp=(i,hat)=>g=>{const z=SPIDERS[i];g.drawImage(spArt(z,0),0,14);if(hat){const j=HATS.findIndex(h=>h.n===hat);drawHat(g,HATS[j],32,14+Math.min(...z.eyes.map(e=>e[1])),1,j)}};
mk('plain',sp(0));for(const n of names)mk(n,g=>{g.translate(-9,-16);sp(0,n)(g)},46,48);mk('gold',g=>g.drawImage(bugArt[3],0,0),bugArt[3].width,bugArt[3].height);return o}"""
BG="""([id,w,h])=>{const k=document.createElement('canvas');k.width=w;k.height=h;const g=k.getContext('2d');g.imageSmoothingEnabled=false;if(godBg(id)){const c=document.createElement('canvas');GBG.draw(id,{w,h,c},2,{lvl:0,stage:0,boss:0,a:1,party:-1});const z=Math.max(w/c.width,h/c.height,1);g.drawImage(c,(w-c.width*z)/2,0,c.width*z,c.height*z)}else{const a=document.createElement('canvas'),b=document.createElement('canvas');paintScene(id,a,b,w,h);g.drawImage(a,0,0);if(THEME[id].stars)for(let i=0;i<60;i++){g.fillStyle=i%3?'#7f93c4':'#fff';g.fillRect(i*97%w,i*61%Math.max(1,h*THEME[id].stars|0),1,1)}if(id==='aurora'){const was=[p,LW,LH];p=g;LW=w;LH=h;paintAurora(2);[p,LW,LH]=was}g.drawImage(b,0,0)}return k.toDataURL()}"""

MORE=re.compile(r'\s*\+\d+ more\s*$')  # "+N more" items become a small note under the bullets and hats

TINT=['#8fa8ff','#0c1230','#101838','#b8c8ff']  # used if the game has no colors for a background

def rgb(c): return [int(c[i:i+2],16)/255 for i in (1,3,5)]
def light(c): return sum(a*b for a,b in zip((.3,.59,.11),rgb(c)))
def palette(c,n):
    '''n clearly different bright colors around c's hue, dealt out in a random order'''
    r,g,b=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in rgb(c)]
    l,m,s=[max(v,0)**(1/3) for v in (.4122*r+.5363*g+.0815*b,.2119*r+.6807*g+.1074*b,.0883*r+.2817*g+.63*b)]
    hue=math.degrees(math.atan2(.0259*l+.7828*m-.8087*s,1.978*l-2.4286*m+.4506*s))
    step=min(48,240/max(n-1,1)); hues=[hue+step*(i-(n-1)/2)+random.uniform(-6,6) for i in range(n)]; random.shuffle(hues)
    return [f'oklch(.82 .16 {h%360:.0f})' for h in hues]

def launch(p):
    try: return p.chromium.launch()
    except Exception:
        for x in ('/opt/pw-browsers/chromium','/usr/bin/google-chrome','/usr/bin/chromium'):
            if os.path.isfile(x): return p.chromium.launch(executable_path=x,args=['--no-sandbox'])
        raise

def main():
    game,content,out=sys.argv[1:4]; scene=sys.argv[4] if len(sys.argv)>4 else random.choice(SCENES)
    data=json.load(open(content,encoding='utf8')); V=re.search(r"VERSION='([\d.]+)'",open(game,encoding='utf8').read()).group(1)
    names=[h['name'] for s in data['sections'] for h in s.get('hats',[])]
    with sync_playwright() as p:
        b=launch(p); g=b.new_page(viewport={'width':390,'height':844})
        g.route('**/fonts.g*/**',lambda r:r.abort()); g.goto('file://'+os.path.abspath(game)); g.wait_for_timeout(1500)
        A=g.evaluate(JS,names); body=''
        web=g.evaluate("()=>{const e=document.querySelector('button.play .wc');return e?new XMLSerializer().serializeToString(e):''}")  # the PLAY button's corner web
        try: tint=g.evaluate("id=>MENUTINT[id]",scene) or TINT  # the game's own menu colors for this background
        except Exception: tint=TINT
        edge=tint[0]; panel=min(tint[1:],key=light); title=max(tint,key=light); colors=palette(edge,len(data['sections']))
        for s,c in zip(data['sections'],colors): s['color']=c  # new colors every picture, so "color" in content.json is ignored
        for s in data['sections']:
            body+=f'<section style="--c:{s["color"]}"><h2>{escape(s["title"])}</h2>'+''.join(f'<p>{escape(i)}</p>' for i in s.get('items',[]) if not MORE.match(i))
            if s.get('hats'): body+='<div class=hats>'+''.join(f'<div class=hat style="--r:{RARITY.get(h["rarity"],"#fff")}"><img src="{A[h["name"]]}"><b>{escape(h["name"])}</b><i>{escape(h["rarity"])}</i><span>{escape(h["how"])}</span></div>' for h in s['hats'])+'</div>'
            body+=''.join(f'<div class=more>{escape(i.strip())}</div>' for i in s.get('items',[]) if MORE.match(i))+'</section>'
        html=f'''<meta charset=utf8><style>@font-face{{font-family:P;src:url(data:font/woff2;base64,{F})}}
*{{box-sizing:border-box;margin:0}}:root{{--z:1px}}main{{--u:var(--z)}}
body{{width:{W}px;height:{H}px;overflow:hidden;position:relative;background:#0d0a26 0 0/100% 100%;image-rendering:pixelated;color:#fff;font:700 30px/1.28 "Liberation Mono",monospace}}
img{{image-rendering:pixelated}}
#frame{{position:absolute;inset:16px;border:6px solid {edge};border-radius:42px;overflow:hidden;box-shadow:inset 0 0 54px {edge}2e;background:#10183859}}
#glow{{position:absolute;inset:16px;border-radius:42px;box-shadow:0 0 42px {edge}a8}}
#frame svg{{position:absolute;top:0;left:0;width:90px;height:90px;fill:none;stroke:{edge};stroke-width:1.3}}#frame svg.r{{left:auto;right:0;transform:scaleX(-1)}}
main{{position:absolute;inset:22px;padding:24px 24px 26px;display:flex;flex-direction:column;justify-content:center;gap:var(--g,14px)}}
header{{--u:min(var(--z),1.3px);display:flex;align-items:center;justify-content:space-between;padding:0 58px 0 74px}}header img{{width:calc(190*var(--u));margin:calc(-6*var(--u)) 0}}
h1{{font:calc(58*var(--u))/1.2 P;color:{title};text-shadow:6px 6px 0 #4a2a82}}h1 small{{display:block;font-size:calc(24*var(--u));color:#fff;margin-top:calc(8*var(--u));text-shadow:3px 3px 0 #4a2a82}}h1 i{{font-style:normal;color:{edge}}}
section{{padding:calc(14*var(--u)) calc(22*var(--u)) calc(16*var(--u));background:{panel}e6;border:3px solid var(--c);border-radius:42px;box-shadow:0 0 16px color-mix(in srgb,var(--c) 35%,transparent)}}
h2{{font:calc(24*var(--u))/1.3 P;color:var(--c);margin-bottom:calc(8*var(--u))}}
section{{font-size:calc(30*var(--u))}}
p{{text-wrap:pretty;padding-left:calc(28*var(--u));position:relative;margin-top:calc(6*var(--u))}}p::before{{content:"";position:absolute;left:0;top:calc(13*var(--u));width:calc(12*var(--u));height:calc(12*var(--u));background:var(--c)}}
.hats{{display:grid;grid-template-columns:1fr 1fr;gap:calc(12*var(--u))}}.hat{{display:grid;grid-template-columns:calc(112*var(--u)) 1fr;column-gap:calc(12*var(--u));align-content:center;border:3px solid var(--r);border-radius:30px;padding:calc(8*var(--u)) calc(12*var(--u))}}
.hat img{{width:100%;grid-row:1/4;align-self:center}}.hat b{{font:calc(17*var(--u))/1.35 P;align-self:end}}.hat i{{font:calc(14*var(--u))/1.7 P;color:var(--r);font-style:normal}}.hat span{{font-size:calc(23*var(--u));line-height:1.15}}
.more{{text-align:right;font-size:calc(23*var(--u));line-height:1.2;color:var(--c);opacity:.85;margin-top:calc(6*var(--u))}}
</style><div id=glow></div><div id=frame>{web}{web.replace('class="wc','class="r wc')}</div><main><header><h1>WEBSHOT<small>What's new <i>v{V}</i></small></h1><img src="{A['plain']}"></header>{body}</main>'''
        q=b.new_page(viewport={'width':W,'height':H}); q.set_content(html); q.wait_for_timeout(500)
        # the biggest text with every bullet on one line; if that would be too small, the biggest that fits at all
        u=q.evaluate('''()=>{const m=document.querySelector('main'),k=[...m.children],s=getComputedStyle(m),room=m.clientHeight-parseFloat(s.paddingTop)-parseFloat(s.paddingBottom),n=k.length-1;
const tall=()=>k.reduce((a,e)=>a+e.offsetHeight,0),set=z=>document.documentElement.style.setProperty('--z',z+'px');
const fits=()=>tall()+14*n<=room&&[...m.querySelectorAll('header,section,.hat')].every(e=>e.scrollWidth<=e.clientWidth+1);
const one=()=>[...m.querySelectorAll('p')].every(e=>e.offsetHeight<1.6*parseFloat(getComputedStyle(e).fontSize));
for(const [lo,ok] of [[1.08,()=>fits()&&one()],[.9,fits]])for(let z=1.6;z>=lo;z-=.01){set(z);if(ok()){m.style.setProperty('--g',Math.min(48,(room-tall())/n)+'px');return z}}return 0}''')
        if not u: b.close(); sys.exit('Too much to fit one phone screen: shorten bullets or hide more behind "+N more".')
        print('text size',round(30*u)); u=g.evaluate(BG,[scene,W//6,H//6])
        q.evaluate("u=>document.body.style.backgroundImage=`url(${u})`",u); q.wait_for_timeout(300)
        q.screenshot(path=out); b.close(); size=os.path.getsize(out)
        if size>MAX_BYTES: os.remove(out); sys.exit(f'Picture is {size} bytes, over the {MAX_BYTES} limit for Discord.')
        print('file size',size,'bytes'); print(out,scene,'v'+V)
main()
