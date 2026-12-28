"""WEBSHOT "Hype" picture: a poster for big updates and the beta. (Routine posts use "Info": make_graphic.py.) Usage:
  python3 make_hype.py GAME_HTML hype.json OUT.png [instagram]
"instagram" (Hype Instagram) makes 1080x1350, the best size for the feed, with no cards and the words in the JSON's
"instagram" part. Instagram's profile grid can trim the sides a little, so what matters stays central.
The game shots are real: the script runs the game and sets up a moment from SHOTS. A new main feature needs a new
entry there. Shots differ a little each run, so look at the result and run it again if one is unlucky.
Otherwise 1080x2340 (one Samsung S26 screen). Both are checked and refused over 8 MB (Discord allows 10 MB)."""
import sys,os,re,json,base64
from html import escape as X
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); W,H=1080,2340; MAX_BYTES=8_000_000
KIT=open(os.path.join(HERE,'make_graphic.py'),encoding='utf8').read(); ART=re.search(r'JS="""(.*?)"""',KIT,re.S).group(1)
F=base64.b64encode(open(os.path.join(HERE,'font.woff2'),'rb').read()).decode()
# name: (screen size, setup once, setup for the shot, bugs as fractions of the screen)
SHOTS={
 'thunderweb':((360,640),"u.chain=2;u.big=2;fused.live=1;enl='live'","stormT=2.6;stormN=8;stormTick=.01;stormWord=null;stormBolts=[]",
   [[.1,.79],[.3,.7],[.52,.8],[.72,.72],[.9,.79],[.16,.57],[.84,.56],[.4,.6],[.62,.6],[.07,.67],[.94,.67],[.24,.46],[.78,.45]]),
 'rampage':((300,560),"u.big=2;u.double=1;fused.allin=1;enl='allin'","erSlam={a:0,x:W/2,y:265,done:new Set()};erEndT=0;rage=3;rageN=20",
   [[.15,.72],[.4,.8],[.65,.74],[.88,.8],[.2,.55],[.85,.56],[.5,.64]]),
}

INSTA_BUGS=[[.1,.55],[.25,.64],[.52,.695],[.78,.64],[.9,.55],[.09,.67],[.92,.67],[.37,.585],[.66,.575]]

def launch(p):
    try: return p.chromium.launch()
    except Exception:
        for x in ('/opt/pw-browsers/chromium','/usr/bin/google-chrome','/usr/bin/chromium'):
            if os.path.isfile(x): return p.chromium.launch(executable_path=x,args=['--no-sandbox'])
        raise

def page(b,game,size,scale=1):
    g=b.new_page(viewport={'width':size[0],'height':size[1]},device_scale_factor=scale)
    g.route('**/fonts.g*/**',lambda r:r.abort()); g.goto('file://'+os.path.abspath(game)); g.wait_for_timeout(1500); return g

def shoot(b,game,name,insta=False):
    size,once,now,bugs=SHOTS[name]; y=265
    if insta: size,bugs,y=(410,524),INSTA_BUGS,236
    now=now.replace('y:265',f'y:{y}'); g=page(b,game,size,1080/410 if insta else 3)
    # a test run with tips, score popups and banners hidden, and the spider held where the poster needs it
    g.evaluate("()=>{for(const t in TIPS)tips[t]=1;start();test=benched=1;"+once+";wave=6;nextWave();banner=0;document.getElementById('pw').style.display='none';text=drawZone=marquee=drawHype=drawShout=drawWin=addStreak=()=>{}}")
    g.wait_for_timeout(2800)
    g.evaluate("P=>{at={x:W/2,y:"+str(y)+"};combo=caughtN=frenzy=0;hype.t=win.t=0;winQ=[];left=20;parts=[];pops=[];shouts=[];bugs=P.map(([a,b],i)=>({x:a*W,y:b*H,v:6,seed:i,col:i%3}));"+now+"}",bugs)
    g.wait_for_timeout(40); g.evaluate("at={x:W/2,y:"+str(y)+"}"); d=g.screenshot(); g.close(); return 'data:image/png;base64,'+base64.b64encode(d).decode()

def main():
    global H
    game,content,out=sys.argv[1:4]; insta=sys.argv[4:]==['instagram']; D=json.load(open(content,encoding='utf8'))
    with sync_playwright() as p:
        b=launch(p); g=page(b,game,(360,640))  # the logo is drawn taller on taller screens
        logo=g.evaluate("document.querySelector('#m canvas.logo').toDataURL()"); web=g.evaluate("new XMLSerializer().serializeToString(document.querySelector('button.play .wc'))")
        cards=''
        strip=''
        if insta:
            H=1350; D={**D,**D['instagram'],'cards':[]}
            if D.get('hats'): A=g.evaluate(ART,D['hats']); strip='<div class="a strip"><b>'+X(D['hats_title'])+'</b>'+''.join(f'<img src="{A[n]}">' for n in D['hats'])+'</div>'
        for c in D['cards']:
            if 'hats' in c:
                A=g.evaluate(ART,c['hats']); pic='<div class=hats>'+''.join(f'<img src="{A[n]}">' for n in c['hats'][:4])+'</div>'
            elif 'player' in c:
                pic='<img style="width:216px;border-radius:14px;image-rendering:auto" src="'+g.evaluate("""async([F,o])=>{const f=new FontFace('Press Start 2P',`url(data:font/woff2;base64,${F})`);await f.load();document.fonts.add(f);return cardPic({...myCard(),...o}).toDataURL()}""",[F,c['player']])+'">'
            else: pic=f'<img style="position:absolute;width:310px;top:-140px;left:0" src="{shoot(b,game,c["shot"])}">'
            cards+=f'<div class=c style="--c:{c["color"]}"><div class=pic>{pic}</div><h2>{X(c["title"])}</h2><p>{X(c["text"])}</p></div>'
        html=f'''<meta charset=utf8><style>@font-face{{font-family:P;src:url(data:font/woff2;base64,{F})}}
*{{box-sizing:border-box;margin:0}}body{{width:1080px;height:2340px;position:relative;overflow:hidden;background:#080a20;color:#fff;font:700 30px/1.25 "Liberation Mono",monospace;text-align:center}}img{{image-rendering:pixelated}}
.hero{{position:absolute;left:0;top:-282px;width:1080px}}.fade{{position:absolute;inset:0;background:linear-gradient(#080a20 0,#080a2099 260px,#080a2000 420px,#080a2000 1230px,#080a20 1420px)}}
#frame{{position:absolute;inset:16px;border:6px solid #8fa8ff;border-radius:42px;overflow:hidden;box-shadow:inset 0 0 54px #8fa8ff40,0 0 30px #8fa8ffa8}}#frame svg{{position:absolute;top:0;left:0;width:90px;height:90px;fill:none;stroke:#8fa8ff;stroke-width:1.3}}#frame svg.r{{left:auto;right:0;transform:scaleX(-1)}}
.a{{position:absolute;left:50px;right:50px}}
.logo{{width:820px;filter:drop-shadow(9px 9px 0 #4a3a9c)}}.tag{{font-size:32px;text-shadow:0 0 8px #000,0 3px 0 #000,3px 0 0 #000,-3px 0 0 #000}}
.new{{display:inline-block;font:26px/1 P;color:#10081c;background:#ffe13a;border-radius:12px;padding:13px 18px 11px}}
h1{{font:84px/1.1 P;margin-top:14px;background:linear-gradient(#fff 20%,#9fd8ff 50%,#2f7bff);-webkit-background-clip:text;color:transparent;filter:drop-shadow(0 7px 0 #0b1f7a) drop-shadow(0 0 22px #2f7bff)}}.sub{{font-size:36px;margin-top:14px}}
.cards{{top:1590px;display:grid;grid-template-columns:repeat(3,1fr);gap:18px}}.c{{border:4px solid var(--c);border-radius:42px;overflow:hidden;background:#101838;box-shadow:0 0 18px color-mix(in srgb,var(--c) 45%,transparent)}}
.pic{{height:226px;overflow:hidden;position:relative;background:#0c1030;display:flex;align-items:center;justify-content:center}}.c h2{{text-wrap:balance;font:22px/1.3 P;color:var(--c);margin:14px 6px 6px}}.c p{{font-size:25px;line-height:1.2;padding:0 14px 18px}}
.hats{{display:grid;grid-template-columns:1fr 1fr;gap:0 26px}}.hats img{{width:104px}}
.btn{{top:2030px;left:80px;right:80px;border-radius:42px;background:linear-gradient(#ffe99a,#ffc23a);color:#2a1408;font:50px/1 P;padding:44px 0 38px;box-shadow:0 10px 0 #a8480a,0 0 50px #ffc23a99}}
.foot{{top:2190px;white-space:pre-line;font-size:29px;color:#cfd8ff}}
</style><img class=hero src="{shoot(b,game,D['shot'],insta)}"><div class=fade></div><div id=frame>{web}{web.replace('class="wc','class="r wc')}</div>
<div class=a style="top:76px"><img class=logo src="{logo}"></div><div class="a tag" style="top:318px">{X(D['tagline'])}</div>
<div class="a word" style="top:1332px"><span class=new>{X(D['badge'])}</span><h1>{X(D['title'])}</h1><div class=sub>{X(D['sub'])}</div></div>
<div class="a cards">{cards}</div><div class="a btn">{X(D['button'])}</div><div class="a foot">{X(D['foot'])}</div>'''
        if insta: html+=strip+'''<style>body{height:1080px}.hero{top:-262px}.fade{background:linear-gradient(#080a20 0,#080a2088 200px,#080a2000 300px,#080a2000 740px,#080a20ee 830px,#080a20 900px)}
.logo{width:656px}.tag,.cards,.foot{display:none}.word{top:764px!important}.word h1{font-size:70px;margin-top:10px}.word .sub{font-size:32px;margin-top:4px}.word .new{font-size:22px;padding:11px 16px 9px}
.btn{top:944px;left:190px;right:190px;font-size:36px;padding:28px 0 23px;box-shadow:0 8px 0 #a8480a,0 0 40px #ffc23a99}
body{height:1350px}.hero{top:-236px}.fade{background:linear-gradient(#080a20 0,#080a2088 200px,#080a2000 300px,#080a2000 790px,#080a20ee 880px,#080a20 950px)}
.word{top:802px!important}.word h1{font-size:76px}.word .sub{font-size:34px;margin-top:8px}.btn{top:1192px;left:130px;right:130px;font-size:44px;padding:32px 0 27px}
.strip{top:1016px;left:130px;right:130px;display:flex;align-items:center;justify-content:space-between;border:4px solid #ffd35c;border-radius:42px;background:#101838;padding:8px 22px 8px 30px;box-shadow:0 0 18px #ffd35c73}.strip b{font:28px/1.4 P;color:#ffd35c;white-space:pre-line;text-align:left}.strip img{width:126px}</style>'''
        q=b.new_page(viewport={'width':W,'height':H}); q.set_content(html); q.wait_for_timeout(600)
        bad=q.evaluate("[...document.querySelectorAll('.a:not(.cards),.c h2,.c p')].filter(e=>e.scrollWidth>e.clientWidth+1).map(e=>e.textContent)")
        if bad: b.close(); sys.exit('Too wide, use fewer words: '+' | '.join(bad))
        q.screenshot(path=out); b.close(); size=os.path.getsize(out)
        if size>MAX_BYTES: os.remove(out); sys.exit(f'Picture is {size} bytes, over the {MAX_BYTES} limit for Discord.')
        print(out,size,'bytes')
main()
