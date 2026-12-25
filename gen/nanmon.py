# -*- coding: utf-8 -*-
"""追加の難問（難関大入試・教員採用試験の型）。gen/nanmon/*.txt を読んで例題の形にする。
書き方：
  @ 単元番号 | 題名      Q 問題   A 考え方   K コツ   S STEPの題 | 本文（次の行からも本文）   = 答え（数式）
  P 練習問題（このあとの S と = は練習の解答）   C 検算（Pythonの式。True になること）
"""
import re,glob,os
from lib import I,D,step
HERE=os.path.dirname(os.path.abspath(__file__))
BR=r'\{((?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*)\}'
def width(t):
    """数式のだいたいの幅（半角の文字数）"""
    t=re.sub(r'\\(begin|end)\{\w+\}|&|\\displaystyle|\\(left|right|[bB]ig[glr]?[lr]?)(?![a-z])','',t)
    t=re.sub(r'\\text\{([^{}]*)\}',lambda m:'漢'*len(m[1]),t); t=re.sub(r'\\overrightarrow|\\overline|\\vec|\\mathrm','',t)
    for _ in range(4): t=re.sub(r'\\[dt]?frac(?:(\d)(\d)|'+BR+BR+r'|(\d)'+BR+r'|'+BR+r'(\d))',lambda m:max((g or '' for g in m.groups()),key=lambda g:len(re.sub(r'\\[a-z]+|[{}^_]','x',g))),t)
    n=0
    for k in re.findall(r'\\qquad|\\quad|\\iff|\\[a-zA-Z]+|\\.|[^\s{}^_]',t):
        n+={'\\qquad':4,'\\quad':2,'\\iff':5,'\\cdots':3,'\\leqq':3,'\\geqq':3,'\\sin':3,'\\cos':3,'\\tan':3,'\\log':3,'\\,':0,'\\ ':1,'\\lim':5,'\\cdot':1.6}.get(k,3 if k in '=<>' else 2.2 if k in '+-' else 2 if ord(k[0])>0x2e80 else 1)
    return n
def cuts(t):
    """かっこの外にある =、≦、⇔ などの位置"""
    d=0;o=[]
    for m in re.finditer(r'\\[a-zA-Z]+|\\.|.',t):
        k=m[0]
        if k in('{','(','\\{','['): d+=1
        elif k in('}',')','\\}',']'): d-=1
        elif d==0 and k in('=','<','\\leqq','\\geqq','\\iff'): o.append((m.start(),k))
    return o
LIM=35
def al(r): return '\\begin{aligned}&'+'\\\\[3pt]&'.join(x.strip() for x in r)+'\\end{aligned}'
def fold(t):
    """スマホの幅に入らない長い数式を、区切りや = ⇔ の前で折り返す"""
    if width(t)<=LIM or '\\begin' in t: return t
    r=re.split(r'\\q?quad(?![a-z])(?!\s*(?:\(|\\text))',t)
    if len(r)>1: return al(r)
    c=cuts(t); i=[p for p,k in c if k=='\\iff']
    C=i or [p for p,_ in c[1:]] or [p for p,_ in c]
    if width(t)>46 and not i: C=[p for p,_ in (c if len(c)<3 else c[1:])]
    if '\\text{よ' in t or not C: return t
    r=[]; st=0; last=None
    for p in C+[len(t)]:
        if last is not None and width(t[st:p])>LIM: r.append(t[st:last]); st=last
        last=p
    r.append(t[st:]); r=[x for x in r if x.strip()]
    if len(r)<2 or (width(r[-1])<6 and width(t)<44): return t
    return al(r)
def fold_ans(t):
    if width(t)<=32 or '\\begin' in t: return t
    m=re.search(r'(.*?\\text\{(?:より|を考えると))、?(.+)$',t)
    h=re.split(r'(?<=。)(?=よって)|(?<=ので、)|(?<=と仮定すると)',t)
    if len(h)>1: r=[x+('}' if x.count('{')>x.count('}') else '') for x in [h[0]]+['\\text{'+y for y in h[1:-1]]]+['\\text{'+h[-1]]
    elif '\\qquad' in t: r=t.split('\\qquad')
    elif m and not re.match(r'^[^{}]{0,2}\}$',m[2]): r=[m[1]+'}',re.sub(r'^\\text\{\}(\\ )?','','\\text{'+m[2])]
    elif re.search(r'\\quad',t): r=t.split('\\quad')
    else: return fold(t)
    return al(r)
def T(s): return re.sub(r'\$(.+?)\$',lambda m:I(m.group(1)),s)
def para(ls):
    o=[]
    for l in ls:
        l=l.strip()
        if not l: continue
        m=re.fullmatch(r'\$\$(.+?)\$\$',l)
        o.append(D(fold(m.group(1))) if m else '<p>'+T(l)+'</p>')
    return ''.join(o)
def qtext(ls):
    return '<br>'.join(D(l.strip()[2:-2]) if l.strip().startswith('$$') else T(l.strip()) for l in ls if l.strip()).replace('<br>\\[','\\[').replace('\\]<br>','\\]')
def parse(txt):
    E=[]; cur=None; b=None
    for l in txt.split('\n'):
        m=re.match(r'([@QAKSPC=]) (.*)',l)
        if not m:
            if b is not None and l.strip(): b.append(l)
            continue
        k,v=m.groups()
        if k=='@':
            u,t=[x.strip() for x in v.split('|',1)]; cur=dict(uid=u,title=t,Q=[],A=[],K=[],S=[],ans=None,P=[],PS=[],pans=None,C=[]); E.append(cur); prac=False
        elif k in 'QAK': b=cur[k]; b.append(v)
        elif k=='P': prac=True; b=cur['P']; b.append(v)
        elif k=='S':
            t,_,r=v.partition(' | '); b=[r] if r else []; cur['PS' if prac else 'S'].append((t,b))
        elif k=='=': cur['pans' if prac else 'ans']=v; b=None
        elif k=='C': cur['C'].append(v); b=None
    return E
def load(uid=None):
    E=[]
    for f in sorted(glob.glob(os.path.join(HERE,'nanmon','*.txt'))): E+=parse(open(f,encoding='utf-8').read())
    return [e for e in E if uid is None or e['uid']==uid]
def example(e):
    st=lambda S:[step(i,T(t),para(b)) for i,(t,b) in enumerate(S,1)]
    return dict(title=e['title'],problem=qtext(e['Q']),approach=para(e['A']),kotsu=T(' '.join(e['K'])),steps=st(e['S']),answer=fold_ans(e['ans']),practice=[qtext(e['P'])],pans=[(''.join(st(e['PS'])),fold_ans(e['pans']))],hard=True)
def check():
    import sympy as sp,math,itertools,fractions,numpy as np
    from scipy import optimize,integrate as quad
    bad=0; E=load()
    for e in E:
        for k in('Q','A','K','S','ans','P','PS','pans','C'):
            if not e[k]: print('抜け',e['uid'],e['title'],k); bad+=1
        for c in e['C']:
            g=dict(sp=sp,math=math,it=itertools,F=fractions.Fraction,np=np,opt=optimize,quad=quad.quad,S=sp.sqrt,R=sp.Rational,x=sp.Symbol('x'),y=sp.Symbol('y'),t=sp.Symbol('t'),n=sp.Symbol('n'),near=lambda a,b,d=1e-6:abs(float(a)-float(b))<d,ok=lambda z:sp.simplify(z)==0)
            try: r=eval(c,g)
            except Exception as ex: r=repr(ex)
            if r is not True and r is not np.True_ and r!=True: print('NG',e['uid'],e['title'],'|',c[:150],'→',r); bad+=1
    import collections
    print(len(E),'問',bad,'件の問題',collections.Counter(e['uid'].split('-')[0] for e in E))
if __name__=='__main__': check()
