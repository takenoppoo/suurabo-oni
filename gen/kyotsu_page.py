# 共通テスト欄（kyotsu.html と k-*.html）を作り、トップの枠とサイトマップに足す。何度動かしてもよい。
#   python3 gen/kyotsu_page.py     （gen/site.py の最後からも呼ばれる）
# 原稿は gen/kyotsu/d1〜d4.txt、図は gen/kyotsu/figs.py、答えの確かめは gen/kyotsu/check.py
import os,re,sys,html,json
HERE=os.path.dirname(os.path.abspath(__file__));DOCS=os.path.join(HERE,'..','docs');sys.path.insert(0,os.path.join(HERE,'kyotsu'))
from load import load
from daihon import cap
from part import PART
import figs
V=1
E=html.escape;MARU='⓪①②③④⑤'
SUB=[('1A','数学I・A'),('2B','数学II・B・C')]
def jbox(k,dbl):
    b=r'\boxed{\,\text{'+k+r'}\,}'
    return r'\boxed{'+b+'}' if dbl else b
def text(s,A):
    """文の中の [[ア]] をマスにする。式の中は TeX、外は span"""
    o=''
    for i,x in enumerate(re.split(r'(\\\(.*?\\\))',s)):
        if i%2: o+=E(re.sub(r'\[\[(.+?)\]\]',lambda m:jbox(m[1],A.get(m[1],'')[:1]=='#'),x),False)
        else: o+=re.sub(r'\[\[(.+?)\]\]',lambda m:f'<span class="kb{" kd" if A.get(m[1],"")[:1]=="#" else ""}">{m[1]}</span>',E(x,False))
    return o
def arg(s,i):
    """s[i] から始まる {…} の中身と、その次の位置"""
    if s[i]!='{': return s[i],i+1
    d=0
    for k in range(i,len(s)):
        d+={'{':1,'}':-1}.get(s[k],0) if s[k-1:k]!='\\' else 0
        if d==0: return s[i+1:k],k+1
def width(s,z=1.0):
    """式のだいたいの横はば（em）"""
    w=0;i=0
    while i<len(s):
        c=s[i]
        if c=='\\':
            m=re.match(r'\\([A-Za-z]+|.)',s[i:]);t=m[1];i+=len(m[0])
            if t in('frac','dfrac'):
                a,i=arg(s,i);b,i=arg(s,i);w+=max(width(a,z),width(b,z))+.25
            elif t=='sqrt': a,i=arg(s,i);w+=width(a,z)+.85
            elif t in('text','mathrm'): a,i=arg(s,i);w+=sum(1 if ord(x)>0x2fff else .55 for x in a)*z
            elif t in('Rightarrow','Leftrightarrow'): w+=1.6
            elif t in('leqq','geqq','le','ge','times','cdot','pm','div','cdots','sim','neq'): w+=1.3*z
            elif t=='qquad': w+=2
            elif t=='quad': w+=1
            elif t in('log','sin','cos','tan','arg'): w+=1.6*z
            elif t in('sum','int'): w+=1.4
            elif t in('left','right','y','overrightarrow','vec','bar','limits','displaystyle','!'): pass
            elif t in(',',' ',';'): w+=.25
            else: w+=.55*z
        elif c in '^_':
            i+=1
            if s[i]=='\\':
                m=re.match(r'\\[A-Za-z]+',s[i:]);i+=len(m[0]);w+=.45
            else: a,i=arg(s,i);w+=width(a,.7) if not(w and c=='_' and '=' in a) else 0
        else:
            i+=1;w+=0 if c in '{} ' else 1.4*z if c in '=<>+' else 1.2*z if c in '-:' else .3*z if c in ',.' else .4*z if c in '()[]|' else (.75 if c.isupper() else .53)*z
    return w
def cut(s,W=12.6):
    """長い式を、かっこの外の「、」→ ⇒ → ＝ の順に行に分ける（スマホで小さくならないように）"""
    if width(s)<=W: return [s]
    for pat,keep in((r',?\s*\\q?quad(?![a-z])',0),(r'\\(?:Left)?[Rr]ightarrow(?![a-z])',1),(r'=',1)):
        P=[];d=0;b=0
        for m in re.finditer(r'\\left(?![a-zA-Z])|\\right(?![a-zA-Z])|'+pat+r'|\\[{}]|[{(\[]|[})\]]',s):
            t=m[0]
            if t[0]=='\\' and t[1] in '{}' or t in('\\left','\\right'): continue
            if t in '{([': d+=1
            elif t in '})]': d-=1
            elif d==0 and s[b:m.start()].strip(' \\'): P.append(s[b:m.start()]);b=m.start() if keep else m.end()
        P.append(s[b:]);P=[x for x in P if x.strip()]
        if len(P)>1:
            o=[P[0]]
            for x in P[1:]:
                y=o[-1]+(x if keep else r',\quad '+x)
                if width(y)<=W: o[-1]=y
                else: o.append(x)
            if len(o)>1 and width(o[-1])<=2.6 and width(o[-2]+o[-1])<=W+3: o[-2:]=[o[-2]+o[-1]]   # 「= 0」だけの行を作らない
            if len(o)==1: return o
            return [z for x in o for z in (cut(x,W) if len(o)>1 else [x])]
    return [s]
def tex(s,A={}):
    f=lambda x:r'\['+E(re.sub(r'\[\[(.+?)\]\]',lambda m:jbox(m[1],A.get(m[1],'')[:1]=='#'),x).replace(r'\y{',r'\textcolor{#c0283c}{'),False)+r'\]'
    return ''.join(f(x) for x in cut(s))
def fig(n):
    g=getattr(figs,n)(False);return f'<div class="figbox">{g}</div>'
def question(p):
    A=p['ans'];o='';L=p['q']
    for l in L:
        if l.startswith('$ '): o+=tex(l[2:],A)
        elif l.startswith('FIG '): o+=fig(l[4:].strip())
        elif l.startswith('TBL '):
            R=[r.split('|') for r in l[4:].split(' // ')]
            o+='<div class="ktw"><table class="tbl">'+''.join('<tr>'+f'<th>{E(r[0])}</th>'+''.join(f'<td>{E(c)}</td>' for c in r[1:])+'</tr>' for r in R)+'</table></div>'
        elif l.startswith('{{'):
            c=l.strip()[2:-2].split('|');c=[c[0]]+c[1:]
            o+=f'<div class="kc"><b>{E(c[0])} の解答群</b><ol>'+''.join(f'<li><span class="m">{MARU[i]}</span> {text(x,{})}</li>' for i,x in enumerate(c[1:]))+'</ol></div>'
        else: o+=f'<p>{text(l,A)}</p>'
    return o
FIX=[('よく気づきました。','信頼区間でも同じことがわかります。'),('その通りです。',''),('そうです。',''),('それだけだと、足りません。','中身が同じ場合だけでは、足りません。')]
def steps(p):
    o='';n=0;pend=[];S=None
    V_=p['v'];i0=next(i for i,l in enumerate(V_) if l.startswith('> '))
    def flush():
        nonlocal o,pend
        o+=''.join(tex(t) for t in pend);pend=[]
    for i,l in enumerate(V_[i0:],i0):
        if l.startswith('> '):
            flush();k=PART[p['id']][n];n+=1
            if n>1:o+='</div></div>'
            o+=f'<div class="step"><div class="sh2"><span class="badge">STEP {n}</span> {f"({k}) " if k!="0" else ""}{E(cap(l[2:]),False)}</div><div class="sb">'
        elif l.startswith('$ '): pend.append(l[2:])
        elif l.startswith('+ '):
            t=cap(l[2:])
            for a,b in FIX:t=t.replace(a,b)
            if t.strip():o+=f'<p>{E(t,False)}</p>'
            flush()
        elif l.startswith('- ') and l.rstrip().endswith('？') and i+1<len(V_) and any(x.startswith('+ ') for x in V_[i+1:i+3]) and not re.search('でしょ？',l):
            flush();o+=f'<p class="kq">Q. {E(cap(l[2:]),False)}</p>'
        else: flush()
    flush();return o+'</div></div>'
def answers(p): return '<div class="ka">'+''.join(f'<div><b>{k}</b><span>{MARU[int(v[1:])] if v[0]=="#" else E(v.replace("-","−"))}</span></div>' for k,v in p['ans'].items())+'</div>'
CSS=f'<link rel="stylesheet" href="kyotsu.css?v={V}">'   # 見た目は docs/kyotsu.css（中身だけ入れ替える移動でも効くよう、style タグにしない）
def shell(title,desc,body,movie):
    h=open(os.path.join(DOCS,'subject-A.html'),encoding='utf-8').read()
    a,b=h.split('<main class="wrap">')[0],h.split('</main>',1)[1]
    a=re.sub('<title>.*?</title>',lambda m:f'<title>{E(title)} | 数ラボ鬼</title>',a);a=re.sub(r'(<meta name="description" content=").*?"',lambda m:m[1]+E(desc)+'"',a)
    a=a.replace('</head>',CSS+'\n</head>',1);b=re.sub(r'<script src="reco\.js[^>]*></script>',f'<script src="kyotsu.js?v={V}" defer></script>' if movie else '',b)
    if movie:b=re.sub('音声：VOICEVOX[^<]*','音声：VOICEVOX:春日部つむぎ ／ VOICEVOX:ずんだもん',b,count=1)
    return a+'<main class="wrap">\n'+body+'\n</main>'+b
def run():
    P=load();MV=json.load(open(os.path.join(HERE,'kyotsu','video.json')));N={s:[p for p in P if p['id'][:2]==s] for s,_ in SUB};SITE='https://takenoppoo.github.io/suurabo-oni'
    body='<p class="crumb"><a href="index.html">ホーム</a> ＞ 共通テスト</p><h1 class="lh"><span class="lbadge">共通テスト</span><span class="lsub">問題一覧</span></h1><p>令和6年度〜令和8年度の共通テスト（本試験）の出題の形をもとに作った、オリジナル問題です。全部の問題に、1段ずつのくわしい解答と、解説動画のらんがあります。</p>'
    for s,nm in SUB:
        body+=f'<h2 class="sh" id="k{s}">{nm}（{len(N[s])}問）</h2>'
        for y in(8,7,6):
            L=[p for p in N[s] if f'令和{y}年度' in p['s']]
            body+=f'<h3 class="gh">令和{y}年度の形</h3><ul class="ulist klist">'+''.join(f'<li class="on"><a href="k-{p["id"]}.html">{E(p["t"],False)}</a><small>{p["s"].split(" ",2)[2]}の形・{p["f"]}</small></li>' for p in L)+'</ul>'
    open(os.path.join(DOCS,'kyotsu.html'),'w',encoding='utf-8').write(shell('共通テスト','共通テスト（令和6〜8年度）の形をもとにしたオリジナル問題と解説動画。',body,False))
    for s,nm in SUB:
        for i,p in enumerate(N[s]):
            d=p['id'];mv=MV.get(d)   # 動画の印（中身のmd5の頭8文字）。動画の本体はR2の kyotsu/
            v=f'<section class="bar navy vid"><h2>解説動画</h2><div class="vidf" data-v="kyotsu/{d}.mp4?v={mv}" data-t="{E(p["t"])}"></div></section>' if mv else ''
            y,sj,q=p['s'].split(' ',2)
            nav='<div class="nav2">'+(f'<a class="g" href="k-{N[s][i-1]["id"]}.html">← 前の問題</a>' if i else '<span></span>')+'<a class="g" href="kyotsu.html">問題一覧</a>'+(f'<a class="g" href="k-{N[s][i+1]["id"]}.html">次の問題 →</a>' if i+1<len(N[s]) else '<span></span>')+'</div>'
            b=f'<p class="crumb"><a href="index.html">ホーム</a> ＞ <a href="kyotsu.html">共通テスト</a> ＞ <a href="kyotsu.html#k{s}">{nm}</a></p><div class="lesson"><h1 class="lh"><span class="lb">共通テスト {nm}　{i+1}</span><span class="ls">{E(p["t"],False)}</span></h1><p class="ks">{y} {sj} {q}の形をもとにしたオリジナル問題です。□には数字または符号が1つずつ、二重の□には解答群の番号が入ります。</p><div class="qbox">{question(p)}</div>{v}'
            b+=f'<div class="bar"><h2>解き方（まず考え方）</h2><p>{text(p["h"],{})}</p></div><div class="bar sol"><h2>解答</h2>{steps(p)}</div><div class="abox"><p class="ah">【正解】</p>{answers(p)}</div><div class="bar"><div class="kotsu"><b>覚え方</b>{E(p["p"],False)}</div></div>{nav}</div>'
            open(os.path.join(DOCS,f'k-{d}.html'),'w',encoding='utf-8').write(shell(f'{p["t"]}（共通テスト {nm}）',f'共通テストの形のオリジナル問題：{p["t"]}。解説動画つき。',b,True))
    # トップの枠
    f=os.path.join(DOCS,'index.html');h=open(f,encoding='utf-8').read();h=re.sub(r'<!--kyotsu-->.*?<!--/kyotsu-->\n','',h,flags=re.S)
    c='<!--kyotsu--><h2 class="sh">共通テスト</h2>\n<div class="cards">'+''.join(f'<a class="card" href="kyotsu.html#k{s}"><span class="lbadge">{nm}</span><strong>共通テストの形 {len(N[s])}問</strong><span class="small">1段ずつの解答つき</span></a>' for s,nm in SUB)+'</div><!--/kyotsu-->\n'
    k='<p class="small">※「準備中」の単元は';assert h.count(k)==1;h=h.replace(k,c+k);open(f,'w',encoding='utf-8').write(h)
    f=os.path.join(DOCS,'sitemap.xml');h=open(f,encoding='utf-8').read();h=re.sub(rf'<url><loc>{SITE}/(?:kyotsu|k-[12][AB]-\d+)\.html</loc></url>\n','',h)
    h=h.replace('</urlset>',''.join(f'<url><loc>{SITE}/{x}.html</loc></url>\n' for x in ['kyotsu']+['k-'+p['id'] for p in P])+'</urlset>');open(f,'w',encoding='utf-8').write(h)
    print('共通テスト',len(P),'問 動画',len(MV))
if __name__=='__main__': run()
