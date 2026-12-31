# 式の画面（すき通ったPNG）を、台本の1行ごとに撮る: python3 slides.py 出力先 [番号...]
import sys,os,json,glob,re
from load import load; from daihon import script; from part import PART
from mondai import order
import figs
from playwright.sync_api import sync_playwright
KX=os.environ.get('KX',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','docs','katex'))
W,H=616,372
def plan(p):
    """行ごとの画面: [{h:見出し, L:[式...], n:新しい式の数, fig:名前, s:しゃべる行 or None}]"""
    E=script(p);h='';L=[];fig=None;big=False;S=[];new=0;Od=[n for n,_ in order(p)];part=Od[0];hn=0
    def card(k):
        """問題用紙を大きく見せる場面"""
        c=Od.index(k);x=('今回の問題は、これです。','今回の問題は、これです。') if c==0 else (f'最後は、({k})です。',f'最後は、カッコ{k}です。') if k==Od[-1] else (f'次は、({k})です。',f'次は、カッコ{k}です。')
        S.append({'h':'問題' if c==0 else f'({k}) の問題','L':[],'n':0,'fig':None,'big':False,'q':k,'part':k,'s':{'t':'s','w':'momo','cap':x[0],'y':x[1]}})
    card(part)
    def push(s):
        nonlocal new
        S.append({'h':h,'L':L[-3:] if len(L)>3 else L[:],'n':min(new,3),'fig':fig,'big':big,'q':0,'part':part,'s':s});new=0
    for i,e in enumerate(E):
        if e['t']=='h':
            if new: push(None)
            k=int(PART[p['id']][hn]);hn+=1
            if k and k!=part: part=k;card(k)
            h=e['x'];L=[];big=False
        elif e['t']=='m':
            L.append(e['x']);new+=1
            if e is E[-1]: push(None)
        elif e['t']=='f': fig=e['x'];big=True
        else: push(e)
    return S
CSS='''*{margin:0;box-sizing:border-box}body{width:%dpx;height:%dpx;background:transparent;color:#fff;overflow:hidden;font-family:"KaTeX_Main","Noto Sans CJK JP"}
#r{display:flex;width:100%%;height:100%%;align-items:center;gap:6px}#f{flex:none;display:flex;justify-content:center}#m{flex:1;min-width:0;display:flex;flex-direction:column;justify-content:center;gap:18px;align-items:center}
.l{white-space:nowrap;text-shadow:0 0 5px #05061a,0 0 5px #05061a,0 2px 3px #05061a}.l.old{opacity:.62}.katex{font-size:1em!important}.katex .text,.katex .cjk_fallback{font-family:"Noto Sans CJK JP",sans-serif;font-weight:700}
.y{color:#ffd63f}svg{max-width:100%%;height:auto}.katex svg{max-width:none}'''%(W,H)
JS=r'''(s)=>{const m=document.getElementById('m'),f=document.getElementById('f');const o=x=>x;
f.innerHTML=s.svg||'';f.style.width=s.svg?(s.big?'100%':'218px'):'0';m.style.display=s.big&&!s.L.length?'none':'flex';const sv=f.querySelector('svg');if(sv&&s.big){sv.style.height=Math.min(330,s.H-14)+'px';sv.style.width='auto'}
const mt=document.createElement('canvas');const top=(t,re)=>{let r=null,m_;re.lastIndex=0;while(m_=re.exec(t)){const p=t.slice(0,m_.index);if((p.match(/\{/g)||[]).length===(p.match(/\}/g)||[]).length&&(p.match(/\\left/g)||[]).length===(p.match(/\\right(?!a)/g)||[]).length){r=[p,t.slice(m_.index+m_[0].length),m_[0]];break}}return r};
const opt={displayMode:false,throwOnError:true,macros:{'\\y':'\\htmlClass{y}{#1}'},trust:true,strict:false};
const wide=(t,w,z)=>{const d=document.createElement('div');d.className='l';d.style.cssText='position:absolute;visibility:hidden;font-size:'+z+'px';document.body.appendChild(d);katex.render('\\displaystyle '+t,d,opt);const q=d.getBoundingClientRect().width;d.remove();return q/w};
const brk=t=>{const w=s.svg&&!s.big?386:600;if(wide(t,w,27)<=1)return t;let q=top(t,/\\ \\Rightarrow\\ /g);if(q)return '\\begin{gathered}\\displaystyle '+q[0]+'\\\\[5pt]\\displaystyle \\Rightarrow\\ '+q[1]+'\\end{gathered}';q=top(t,/,\s*\\(quad|\\ |  ) ?/g);if(q)return '\\begin{gathered}\\displaystyle '+q[0]+'\\\\[5pt]\\displaystyle '+q[1]+'\\end{gathered}';q=top(t,/=/g);if(q)return '\\begin{gathered}\\displaystyle '+q[0]+'\\\\[5pt]\\displaystyle ='+q[1]+'\\end{gathered}';return t};
document.getElementById('r').style.height=s.H+'px';m.innerHTML='';const n=s.L.length;s.L.forEach((t,i)=>{const d=document.createElement('div');d.className='l'+(i<n-Math.max(1,s.n)?' old':'');katex.render('\\displaystyle '+brk(t),d,opt);d.dataset.k=i;m.appendChild(d)});
const w=s.svg&&!s.big?386:600,base=s.svg&&!s.big?36:46;let b=base;const ls=[...m.children];
for(let q=0;q<30;q++){let h=0;ls.forEach(d=>{d.style.fontSize=b+'px';const z=d.scrollWidth>d.clientWidth?d.scrollWidth:d.getBoundingClientRect().width;const k=Math.min(1,w/z);d.style.fontSize=b*k+'px';h+=d.getBoundingClientRect().height});if(h+18*(n-1)<=s.H-14)break;b*=.94}
return ls.map(d=>{const r=d.getBoundingClientRect();return [r.x,r.y,r.width,r.height,parseFloat(d.style.fontSize)]})}'''
def shoot(out,only=None):
    exe=sorted(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome'))[-1]
    html=f'<!doctype html><meta charset=utf-8><link rel=stylesheet href="file://{KX}/katex.min.css"><style>{CSS}</style><div id=r><div id=f></div><div id=m></div></div><script src="file://{KX}/katex.min.js"></script>'
    os.makedirs(out,exist_ok=True);t=f'{out}/_{os.getpid()}.html';open(t,'w').write(html);small=[]
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path=exe);g=b.new_page(viewport={'width':W,'height':H});g.goto('file://'+t)
        g.evaluate(JS,{'L':['\\text{あ}\\frac12\\sqrt2\\sum\\{\\mathcal{A}\\left(\\frac11\\right)'],'n':1});g.evaluate('document.fonts.ready.then(()=>1)')
        for P in load():
            if only and P['id'] not in only: continue
            M=[]
            T=json.load(open(f"{out}/{P['id']}_q.json"))
            for k,s in enumerate(plan(P)):
                if s['q']: M.append({'box':[],'n':0});continue
                a={**s,'svg':getattr(figs,s['fig'])(True) if s['fig'] else ''};a.pop('s');a['H']=H-T[str(s['part'])]['th']-4
                bx=g.evaluate(JS,a);g.screenshot(path=f"{out}/{P['id']}_{k}.png",omit_background=True)
                n=len(s['L']);M.append({'box':bx,'n':s['n']})
                for t_,r in zip(s['L'],bx):
                    if r[4]<20: small.append((P['id'],k,round(r[4]),t_))
            json.dump(M,open(f"{out}/{P['id']}.json",'w'))
        b.close()
    os.remove(t);print('小さい式',*small,sep='\n')
if __name__=='__main__': shoot(sys.argv[1],sys.argv[2:] or None)
