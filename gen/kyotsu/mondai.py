# 動画の中に出す問題文の絵: 問題用紙（全体）と、解説中に上に残す帯
#   python3 mondai.py 出力先 [番号...]  →  番号_q小問.png（932×384）、番号_t小問.png（612×高さ）、番号_q.json
import sys,os,json,glob,re
HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,os.path.join(HERE,'..')]
from load import load
from part import PART
import kyotsu_page as K
K.cut=lambda s,W=0:[s]   # 横に広いので、式は行に分けない
from playwright.sync_api import sync_playwright
KX=os.environ.get('KX',os.path.join(HERE,'..','..','docs','katex'))
def parts(p):
    """問題文を {0:はじめの文, 1:(1)の行, ...} に分ける"""
    o={0:[]};n=0
    for l in p['q']:
        m=re.match(r'\((\d)\)',l)
        if m: n=int(m[1]);o[n]=[]
        o[n].append(l)
    return o
def order(p):
    """動画で出す小問の順と、その用紙にのせる小問"""
    Q=parts(p);v=[]
    for c in PART[p['id']]:
        n=int(c)
        if n and n not in v:v.append(n)
    o=[];last=0
    for n in v:o.append((n,[k for k in Q if last<k<=n]));last=n
    return o
# 上の帯で長くなりすぎる小問は、短くした文を出す（用紙のほうは全文）
STRIP={('1A-11',3):[r'(3) 20人中15人が「新しいほうがよい」。「半々」と仮定してコインを投げると、15枚以上の割合は [[コ]].[[サ]] %。5%未満なら起こらないとみなすとき、多いと [[シ]]。14人だったら [[ス]]。'],
('1A-19',2):[r'(2) 勝つ確率はすべて \(\frac12\)。Aが3勝する確率 \(\frac1{[[イ]]}\)、3勝チームがある確率 \(\frac{[[ウ]]}{[[エ]]}\)、1位が3チームの確率 \(\frac{[[オ]]}{[[カ]]}\)、1位が2チームの確率 \(\frac{[[キ]]}{[[ク]]}\)'],
('2B-07',2):[r'(2) \(\sin x=\cos([[ク]])\) と直して、\(\cos3x=\sin x\)（\(0\leqq x\leqq\pi\)）を解くと',r'\(x=\dfrac{\pi}{[[ケ]]},\ \dfrac{[[コ]]\pi}8,\ \dfrac{[[サ]]\pi}4\)'],
('2B-15',1):[r'(1) \(\sin(\alpha+\beta)+\sin(\alpha-\beta)=2\sin\alpha\,[[ア]]\)、\(\sin A+\sin B=\sqrt{[[イ]]}\cos\frac{A-B}{[[ウ]]}\)',r'\(A=B=\frac{\pi}{[[エ]]}\) のとき最大値 \(\sqrt{[[イ]]}\) をとる。']}
CSS='''*{box-sizing:border-box;margin:0}body{background:transparent;font-family:"Noto Sans CJK JP";color:#14162c;font-weight:500}
#q{width:932px;height:384px;background:#fff;border-radius:18px;border:4px solid #d6234b;padding:12px 20px;overflow:hidden;display:flex;gap:14px;align-items:center}#a{flex:1;min-width:0}#g{flex:none}#g svg{height:250px;width:auto;max-width:330px;display:block}
#t{width:612px;background:#fff;border-radius:12px;padding:5px 11px;border-left:7px solid #d6234b}
p{line-height:1.62}#t p{line-height:1.42}#t .katex{font-size:1.06em}#t .katex-display{margin:.1em 0!important}.st{color:#3a3e5c}.now{border-top:2px dashed #e39aab;margin-top:5px;padding-top:5px}.now:first-child{border:0;margin:0;padding:0}
.kb{display:inline-block;border:1.6px solid #222;padding:0 .4em;margin:0 .12em;line-height:1.25;font-weight:700}.kb.kd{border:3.5px double #222}.katex{font-size:1.1em}.katex-display{margin:.3em 0!important}
.kc{border:1px dashed #b98;border-radius:8px;padding:1px 10px;margin:4px 0;font-size:.92em;display:flex;gap:12px;align-items:center}.kc>b{flex:none}.kc ol{list-style:none;padding:0;display:flex;flex-wrap:wrap;gap:0 18px;line-height:1.5}.kc .m{color:#d6234b;font-weight:700}
.tbl{border-collapse:collapse;margin:3px 0;font-size:.92em}.tbl td,.tbl th{border:1px solid #777;padding:1px 9px}.figbox{display:none}'''
JS='''([h,g,strip])=>{document.body.innerHTML=strip?'<div id=t></div>':'<div id=q><div id=a></div><div id=g></div></div>';const a=document.getElementById(strip?'t':'a');a.innerHTML=h;if(!strip)document.getElementById('g').innerHTML=g;
renderMathInElement(a,{delimiters:[{left:"\\\\[",right:"\\\\]",display:true},{left:"\\\\(",right:"\\\\)",display:false}],throwOnError:true,strict:false});
let z=strip?20:33;const lo=strip?13:13,mh=strip?122:352;for(;z>lo;z-=.5){a.style.fontSize=z+'px';const R=a.getBoundingClientRect().right-(strip?9:0),w=[...a.querySelectorAll('.base,.tbl')].some(d=>d.getBoundingClientRect().right>R);if(!w&&(strip?a.offsetHeight-10:a.scrollHeight)<=mh)break}
const r=document.getElementById(strip?'t':'q').getBoundingClientRect();return [z,Math.ceil(r.height)]}'''
def html(p,L,fig=True): return K.question({**p,'q':[l for l in L if not l.startswith('FIG ')]})
def shoot(out,only=None):
    exe=sorted(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome'))[-1];os.makedirs(out,exist_ok=True);t=f'{out}/_q{os.getpid()}.html'
    open(t,'w').write(f'<!doctype html><meta charset=utf-8><link rel=stylesheet href="file://{KX}/katex.min.css"><style>{CSS}</style><body></body><script src="file://{KX}/katex.min.js"></script><script src="file://{KX}/auto-render.min.js"></script>')
    with sync_playwright() as w:
        b=w.chromium.launch(executable_path=exe);g=b.new_page(viewport={'width':932,'height':384});g.goto('file://'+t)
        g.evaluate(JS,[r'<p>あ\(\frac12\sqrt2\mathcal A\sum\)</p>','',False]);g.evaluate('document.fonts.ready.then(()=>1)')
        for p in load():
            if only and p['id'] not in only: continue
            Q=parts(p);M={}
            for i,(n,ns) in enumerate(order(p)):
                F=[l[4:].strip() for l in p['q'] if l.startswith('FIG ')]
                h=(f'<div class="st">{html(p,Q[0])}</div>' if Q[0] else '')+''.join(f'<div class="now">{html(p,Q[k])}</div>' for k in ns)
                z=g.evaluate(JS,[h,''.join(K.figs.__dict__[f](False) for f in F),False]);g.screenshot(path=f"{out}/{p['id']}_q{n}.png",omit_background=True)
                L=STRIP.get((p['id'],n)) or [l for l in Q[n] if not l.startswith(('{{','TBL ','FIG '))]
                s=g.evaluate(JS,[html(p,L),'',True]);g.screenshot(path=f"{out}/{p['id']}_t{n}.png",omit_background=True,clip={'x':0,'y':0,'width':612,'height':s[1]})
                txt=re.sub(r'\\[a-zA-Z]+|[\\{}$^_|\[\]]','',''.join(Q[0]*(i==0)+sum((Q[k] for k in ns),[])))
                M[n]={'z':z[0],'tz':s[0],'th':s[1],'len':len(txt)}
            json.dump(M,open(f"{out}/{p['id']}_q.json",'w'));print(p['id'],*(f"{k}:{m['z']}/{m['tz']}/{m['th']}/{m['len']}" for k,m in M.items()))
        b.close()
    os.remove(t)
if __name__=='__main__': shoot(sys.argv[1],sys.argv[2:] or None)
