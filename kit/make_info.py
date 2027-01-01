"""WEBSHOT "Info" picture for routine updates: a few big changes, each with its own art from the game. Usage:
  python3 make_info.py GAME_HTML content.json OUT.png [scene]
content.json (see example-info.json), sorted into categories:
  "features": 1 to 5 big changes, biggest first (the first gets the wide spot), each with "title", "text", "art" (1 to 5
    pictures) and "tag", the category on its label: NEW, CHANGED or FIXED (NEW if left out)
  "buffs" and "nerfs": what got easier, stronger or cheaper, and what got harder, weaker or pricier. Up to 7 lines each,
    9 together, each {"text", "art"} with one small picture (art can be left out). Use at most 3 features with long lists.
  "more": how many other changes there are, shown as "+N more" in the corner
Art names: skin:SPIDER.SKIN  shiny:SPIDER.SKIN  spider:SPIDER  hat:NAME  scene:ID  card:SPIDER.SKIN  card:full.SKIN (Masterweave)
  power:KEY  fusion:KEY  enlightened:KEY  blessing:mirror|rainbow|bull|dead  bug:NUMBER (0 green, 1 blue, 2 red, 3 gold, 4 steel,
  5 wasp, 6 Giant moth, 7 slick, 8 egg sac, 9 Queen Wasp, 10 Bone Centipede, 11 Enlightened Moth, 12 Thief fly)
The script stops if a name isn't in the game. The picture is always 1080x2340, one full Samsung S26 screen."""
import os
HERE=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE,'make_graphic.py'),encoding='utf8').read().rsplit('main()',1)[0])  # shared colors, backgrounds and sizes
PIC="""async a=>{const i=a.indexOf(':'),k=a.slice(0,i),v=a.slice(i+1),no=()=>{throw Error('Not in the game: '+a)};
const cut=c=>{const g=c.getContext('2d'),w=c.width,h=c.height,d=g.getImageData(0,0,w,h).data;let l=w,t=h,r=0,b=0;for(let y=0;y<h;y++)for(let x=0;x<w;x++)if(d[(y*w+x)*4+3]>20){l=Math.min(l,x);r=Math.max(r,x);t=Math.min(t,y);b=Math.max(b,y)}
 if(r<l)no();const o=document.createElement('canvas');o.width=r-l+1;o.height=b-t+1;o.getContext('2d').drawImage(c,-l,-t);return[o.toDataURL(),o.width,o.height]};
const mk=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'));return cut(c)};
const Z=id=>SPIDERS.find(s=>s.id===id)||no(),skinOk=id=>SHOP[0][2].some(s=>s[0]===id)||no();
const svg=s=>{const e=new DOMParser().parseFromString(s,'text/html').querySelector('svg');e.setAttribute('xmlns','http://www.w3.org/2000/svg');return['data:image/svg+xml;base64,'+btoa(unescape(encodeURIComponent(new XMLSerializer().serializeToString(e)))),16,16]};
if(k==='spider')return mk(64,60,g=>g.drawImage(spArt(Z(v),0,'classic'),0,0));
if(k==='skin'||k==='shiny'){const[z,id]=v.split('.');skinOk(id);if(k==='shiny'&&!SHINY[id])no();return mk(64,60,g=>withShy(k==='shiny'?1:0,()=>g.drawImage(spArt(Z(z),0,id),0,0)))}
if(k==='hat'){const j=HATS.findIndex(h=>h.n===v),z=SPIDERS[0];if(j<0)no();return mk(64,74,g=>{g.drawImage(spArt(z,0,'classic'),0,14);drawHat(g,HATS[j],32,14+Math.min(...z.eyes.map(e=>e[1])),1,j)})}
if(k==='bug'){if(!(+v>=0&&+v<=12))no();return cut(bugPic(+v))}
if(k==='card'){const[z,id]=v.split('.');if(z==='full'?id!=='velvet'&&!MW.some(m=>m[0]===id):!(z==='all'||Z(z))||!skinOk(id))no();await PACKART.warm();const f=bnFace({z,id});return[f.k.toDataURL(),f.k.width,f.k.height]}
if(k==='power'){if(!ICON[v])no();return svg(icon(v))}
if(k==='fusion'||k==='enlightened'){if(!FLOGO[v])no();return svg(fuseIcon(v,k==='enlightened'))}
if(k==='blessing'){if(!BL.ART[v])no();return svg(BL.svg(v))}
no()}"""

def main():
    game,content,out=sys.argv[1:4]; scene=sys.argv[4] if len(sys.argv)>4 else random.choice(SCENES)
    D=json.load(open(content,encoding='utf8')); F_=D['features']; V=re.search(r"VERSION='([\d.]+)'",open(game,encoding='utf8').read()).group(1)
    L_=[(n,c,D.get(k) or []) for k,n,c in(('buffs','BUFFS','#7dff8a'),('nerfs','NERFS','#ff6b7a'))]
    if not 1<=len(F_)<=5: sys.exit('Use 1 to 5 features.')
    if any(len(x)>7 for _,_,x in L_) or sum(len(x) for _,_,x in L_)>9: sys.exit('Too many buffs or nerfs: 7 each, 9 together. Combine some.')
    if any(f.get('tag','NEW') not in('NEW','CHANGED','FIXED') for f in F_): sys.exit('A tag must be NEW, CHANGED or FIXED.')
    with sync_playwright() as p:
        b=launch(p); g=b.new_page(viewport={'width':390,'height':844})
        g.route('**/fonts.g*/**',lambda r:r.abort()); g.goto('file://'+os.path.abspath(game)); g.wait_for_timeout(1500)
        web=g.evaluate("()=>{const e=document.querySelector('button.play .wc');return e?new XMLSerializer().serializeToString(e):''}")
        logo=g.evaluate("()=>document.querySelector('#m canvas.logo').toDataURL()")
        try: tint=g.evaluate("id=>MENUTINT[id]",scene) or TINT
        except Exception: tint=TINT
        edge=tint[0]; panel=min(tint[1:],key=light); body=''
        wide=[i==0 or (i==len(F_)-1 and len(F_)%2==0) for i in range(len(F_))]  # an even number of tiles ends with a second wide one
        for f,c,w in zip(F_,palette(edge,len(F_)),wide):
            art=''
            for a in f['art'][:5]:
                if a.startswith('scene:'):
                    if not g.evaluate("id=>!!SHOP[2][2].some(s=>s[0]===id)||!!GBG[id]||!!THEME[id]",a[6:]): sys.exit('Not in the game: '+a)
                    art+=f'<div class=sc style="background-image:url({g.evaluate(BG,[a[6:],150,260])})"></div>'
                else:
                    u,x,y=g.evaluate(PIC,a); art+=f'<div class="i {a.split(":")[0]}"><img src="{u}" data-r="{x/y}"></div>'
            body+=f'<section class="{"w" if w else ""}" style="--c:{c}"><b class=tag>{f.get("tag","NEW")}</b><div class="art n{len(f["art"][:5])}">{art}</div><h2>{escape(f["title"])}</h2><p>{escape(f["text"])}</p></section>'
        rows=sum(1 for w in wide if w)+sum(1 for w in wide if not w)/2
        ups=''
        for n,c,x in L_:
            li=''
            for e in x:
                u=g.evaluate(PIC,e['art'])[0] if e.get('art') else ''
                li+=f'<li>{f"""<img src="{u}">""" if u else "<u></u>"}<span>{escape(e["text"])}</span></li>'
            if li: ups+=f'<div class=up style="--c:{c}"><b>{n}</b><ul>{li}</ul></div>'
        more=f'<div class=more>+{int(D["more"])} more</div>' if D.get('more') else ''
        html=f'''<meta charset=utf8><style>@font-face{{font-family:P;src:url(data:font/woff2;base64,{F})}}
*{{box-sizing:border-box;margin:0}}body{{width:{W}px;height:{H}px;overflow:hidden;position:relative;background:#0d0a26 0 0/100% 100%;image-rendering:pixelated;color:#fff;font:700 34px/1.24 "Liberation Mono",monospace;text-align:center}}
#frame{{position:absolute;inset:16px;border:6px solid {edge};border-radius:42px;overflow:hidden;box-shadow:inset 0 0 54px {edge}2e;background:#0b0d2a4d}}#glow{{position:absolute;inset:16px;border-radius:42px;box-shadow:0 0 42px {edge}a8}}
#frame svg{{position:absolute;top:0;left:0;width:90px;height:90px;fill:none;stroke:{edge};stroke-width:1.3}}#frame svg.r{{left:auto;right:0;transform:scaleX(-1)}}
main{{position:absolute;inset:22px;padding:44px 26px 30px;display:flex;flex-direction:column;gap:22px}}
header img{{width:640px;image-rendering:pixelated;filter:drop-shadow(7px 7px 0 #0009)}}header div{{font:30px/1 P;margin-top:14px;text-shadow:4px 4px 0 #000}}header i{{font-style:normal;color:{edge}}}
.grid{{flex:1;min-height:0;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1.3fr{" 1fr"*(math.ceil(rows)-1)};gap:22px}}
section{{min-width:0;min-height:0;display:flex;flex-direction:column;overflow:hidden;background:{panel}e6;border:4px solid var(--c);border-radius:42px;box-shadow:0 0 20px color-mix(in srgb,var(--c) 40%,transparent);padding-bottom:22px}}.w{{grid-column:1/3}}
.art{{flex:1;min-height:0;display:flex;align-items:center;justify-content:center;gap:14px;padding:56px 18px 6px;background:radial-gradient(closest-side,color-mix(in srgb,var(--c) 30%,transparent),transparent)}}
.i{{flex:1 1 0;min-width:0;height:100%;display:flex;align-items:center;justify-content:center}}.i img{{width:100%;height:100%;object-fit:contain;image-rendering:pixelated;filter:drop-shadow(0 6px 0 #0008)}}
.i.power,.i.fusion,.i.enlightened,.i.blessing{{max-width:270px}}.sc{{flex:1;height:100%;border-radius:22px;border:3px solid #fff9;background-size:cover;background-position:50% 60%;image-rendering:pixelated}}.art:has(.sc){{gap:10px;padding:56px 18px 10px}}
h2{{font:30px/1.25 P;color:var(--c);padding:10px 14px 0;text-shadow:3px 3px 0 #000;text-wrap:balance}}.w h2{{font-size:42px}}p{{padding:8px 20px 0;text-wrap:balance}}.w p{{font-size:38px}}
.up{{background:{panel}e6;border:4px solid var(--c);border-radius:42px;padding:18px 26px;text-align:left;font-size:31px}}.up b{{display:block;font:30px/1.2 P;color:var(--c);text-shadow:3px 3px 0 #000;padding-bottom:8px}}
.up ul{{list-style:none;padding:0}}.up li{{display:flex;align-items:center;gap:18px;padding:5px 0}}.up li img,.up li u{{flex:none;width:48px;height:48px;object-fit:contain;image-rendering:pixelated}}.up li u{{width:16px;height:16px;margin:0 16px;background:var(--c)}}.up li span{{flex:1;min-width:0}}
section{{position:relative}}.tag{{position:absolute;left:0;top:0;z-index:1;font:20px/1 P;color:#0b0820;background:var(--c);padding:14px 20px 12px 24px;border-radius:0 0 22px 0}}
.more{{align-self:flex-end;font:30px/1 P;color:{edge};text-shadow:4px 4px 0 #000;padding:2px 20px 4px}}
</style><div id=glow></div><div id=frame>{web}{web.replace('class="wc','class="r wc')}</div><main><header><img src="{logo}"><div>What's new <i>v{V}</i></div></header><div class=grid>{body}</div>{ups}{more}</main>'''
        q=b.new_page(viewport={'width':W,'height':H}); q.set_content(html)
        q.evaluate("u=>{document.body.style.backgroundImage=`url(${u})`}",g.evaluate(BG,[scene,W//6,H//6])); q.wait_for_timeout(500)
        bad=q.evaluate("""()=>[...document.querySelectorAll('h2,p,.up span')].filter(e=>e.scrollWidth>e.clientWidth+1||e.offsetHeight>(e.tagName==='P'?3.2:2.6)*1.25*parseFloat(getComputedStyle(e).fontSize)).map(e=>e.textContent)""")
        small=q.evaluate("()=>[...document.querySelectorAll('.art')].some(e=>e.clientHeight<150)")
        if bad or small: b.close(); sys.exit('Too many words, shorten: '+' | '.join(bad or ['titles and texts']))
        q.screenshot(path=out); b.close(); size=os.path.getsize(out)
        if size>MAX_BYTES: os.remove(out); sys.exit(f'Picture is {size} bytes, over the {MAX_BYTES} limit for Discord.')
        print(out,scene,'v'+V,size,'bytes')
main()
