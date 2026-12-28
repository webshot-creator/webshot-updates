"""WEBSHOT update graphic. Usage:
  python3 make_graphic.py GAME_HTML content.json OUT.png [scene]
GAME_HTML is the current game page (index.html of the Web Shot artifact). Needs Python Playwright with Chromium.
The scene is random when left out. The version number is read from the game."""
import sys,json,re,random,base64,os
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
        for s in data['sections']:
            body+=f'<section style="--c:{s["color"]}"><h2>{escape(s["title"])}</h2>'+''.join(f'<p>{escape(i)}</p>' for i in s.get('items',[]) if not MORE.match(i))
            if s.get('hats'): body+='<div class=hats>'+''.join(f'<div class=hat style="--r:{RARITY.get(h["rarity"],"#fff")}"><img src="{A[h["name"]]}"><b>{escape(h["name"])}</b><i>{escape(h["rarity"])}</i><span>{escape(h["how"])}</span></div>' for h in s['hats'])+'</div>'
            body+=''.join(f'<div class=more>{escape(i.strip())}</div>' for i in s.get('items',[]) if MORE.match(i))+'</section>'
        html=f'''<meta charset=utf8><style>@font-face{{font-family:P;src:url(data:font/woff2;base64,{F})}}
*{{box-sizing:border-box;margin:0}}body{{width:1080px;padding:44px;background:#0d0a26 0 0/100% 100%;image-rendering:pixelated;color:#fff;font:700 31px/1.35 "Liberation Mono",monospace}}
img{{image-rendering:pixelated}}header{{display:flex;align-items:center;justify-content:space-between;height:auto;padding-top:26px!important;padding-bottom:26px!important;padding:0 26px;background:rgba(16,11,40,.8);border:4px solid #ffe08a;border-radius:18px}}header img{{width:224px}}
h1{{font:62px/1.35 P;color:#ffe08a;text-shadow:6px 6px 0 #4a2a82}}h1 small{{display:block;font-size:30px;color:#fff;margin-top:12px;text-shadow:4px 4px 0 #4a2a82}}
.now{{display:block;margin-top:22px;padding-top:18px;border-top:3px dashed #ffe08a88;font-size:34px;line-height:1.4;color:#fff;text-shadow:none}}.now i{{display:block;font-style:normal;font-size:20px;color:#8fff5a;margin-bottom:6px}}
section{{margin-top:26px;padding:26px 28px;background:rgba(16,11,40,.8);border:4px solid var(--c);border-radius:18px}}h2{{font:28px/1.3 P;color:var(--c);margin-bottom:16px}}
p{{padding-left:34px;position:relative;margin-top:10px}}p::before{{content:"";position:absolute;left:0;top:13px;width:14px;height:14px;background:var(--c)}}
.more{{margin-top:16px;text-align:right;font-size:23px;line-height:1.2;color:var(--c);opacity:.8}}
em{{font-style:normal;color:var(--c)}}.hats{{display:grid;grid-template-columns:1fr 1fr;gap:18px}}.hat{{display:grid;grid-template-columns:150px 1fr;column-gap:14px;align-content:center;border:3px solid var(--r);border-radius:14px;padding:14px}}
.hat img{{width:150px;grid-row:1/4;align-self:center}}.hat b{{font:20px/1.4 P;align-self:end}}.hat i{{font:17px/1.8 P;color:var(--r);font-style:normal}}.hat span{{font-size:25px;line-height:1.2}}</style><header><h1>WEBSHOT<small>What's new</small><span class=now><i>NOW WORKING ON</i>v{V}</span></h1><img src="{A['plain']}"></header>{body}'''
        q=b.new_page(viewport={'width':1080,'height':800}); q.set_content(html); q.wait_for_timeout(500)
        h=q.evaluate('document.body.scrollHeight'); u=g.evaluate(BG,[scene,180,round(h/6)])
        q.evaluate("u=>document.body.style.backgroundImage=`url(${u})`",u); q.wait_for_timeout(300)
        q.screenshot(path=out,full_page=True); b.close(); print(out,scene,'v'+V)
main()
