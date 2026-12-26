# -*- coding: utf-8 -*-
"""数ラボと同じ仕組み（ログイン・星・カレンダー・テスト表・AI質問・BGM・読み上げ音声）を docs/ の全ページに組み込む。
使い方: python gen/integrate.py   （site.py の最後にも自動で動く。何度実行しても同じ結果になる）
必要なもの: pip install sudachipy sudachidict_core beautifulsoup4"""
import re,os,sys,json,glob,hashlib,html
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE); DOCS=os.path.join(ROOT,"docs")
sys.path[:0]=[HERE,ROOT,os.path.join(ROOT,"voice_tools")]
from bs4 import BeautifulSoup, NavigableString
import yomi
from curriculum import SUBJECTS
SITE_URL="https://takenoppoo.github.io/suurabo-oni"
V="1"
from mathfix import fixmath
SEG=re.compile(r'\\\(.+?\\\)|\\\[.+?\\\]',re.S)
BLOCK={'p','div','li','tr','table','ol','ul','h2'}
def _strip(out):
    # かける（−2）は「かけるマイナス2」と読む（{(−2)} は mathfix.py の目印）。行間の指定 [8pt] は読まない
    return [re.sub(r'(\\cdot|\\times)\{\((-[^()]*)\)\}',r'\1\2',re.sub(r'\\\\\[\d+pt\]',r'\\\\',x.strip())) for x in out if x.strip()]
def lines(el):
    """要素の文を、行のリストにする（図・答マーク・バッジは読まない）"""
    out=['']
    def nl():
        if out[-1].strip(): out.append('')
    def w(n):
        for c in n.children:
            if isinstance(c,NavigableString):
                t=str(c).replace('\n',' ')
                pos=0
                for m in re.finditer(r'\\\[.+?\\\]',t,re.S):
                    out[-1]+=t[pos:m.start()]; nl(); out[-1]+=m.group(0); nl(); pos=m.end()
                out[-1]+=t[pos:]; continue
            cl=c.get('class') or []
            if c.name in('img','svg') or {'figbox','mark','ah','badge','small'}&set(cl): continue
            if c.name=='br': nl(); continue
            b=c.name in BLOCK
            if b: nl()
            w(c)
            if c.name in('td','th'): out[-1]+='、'
            if b: nl()
    # 「最小値 −7」「初項 −2」など、言葉や区切りのすぐ後ろの − は「ひく」ではなく「マイナス」と読む（「左辺−右辺」は引き算）
    minus=lambda x:re.sub(r'(\\text\{(?!左辺)[^{}]*\}|\\mid|\\\\|^\\\[\(\d\)|\\q?quad\(\d\))((?:\\ |\s)*)-\s*(?=[\d\\a-z])(?!\\text)',r'\1\2\\text{マイナス}',x)
    w(el); return [minus(x) for x in _strip(out)]
END=re.compile(r'[。．！？]$')
def say(el,mode='step'):
    r=[]
    for l in lines(el):
        t=yomi.line(l,mode)
        if t.strip('、。 '): r.append(t.strip('、'))
    return r
def ptext(ls): return "\n".join(x for x in ls if x)
def part(id,label,text):
    text=re.sub(r'\n+','\n',text).strip()
    return dict(id=id,label=label,text=text,h=hashlib.sha1(text.encode()).hexdigest()[:10])
def answer(r):
    if not r: return ''
    r=list(r); last=r[-1]
    if not re.search(r'(です|ます|る|い|イジョウ|イカ|ミマン|オオキイ|チイサイ|ナリタツ|トオル|デアル|。)$',last): r[-1]=last+'になります'
    return 'トウアンは、'+"\n".join(r)
def parts_e(d,i):
    P=[]; L=d.select_one('.lesson'); t=L.select_one('.lh .ls').get_text().split('　',1)[-1]
    P.append(part('q','問題',ptext([f'レイダイ{i}。',yomi.line(t)]+say(L.select_one('.qbox')))))
    b=L.select_one('.bar'); k=b.select_one('.kotsu'); kk=[]
    if k:
        k.extract(); k.b.extract(); kk=['コツ。']+say(k)
    b.h2.extract(); P.append(part('h','考え方',ptext(['トキカタとコツです。']+say(b)+kk)))
    for n,s in enumerate(L.select('.bar.sol .step'),1):
        h=s.select_one('.sh2'); h.select_one('.badge').extract()
        P.append(part(f's{n}',f'STEP {n}',ptext([f'ステップ{n}。',yomi.line(h.get_text(' ',strip=True)).rstrip('。')+'。']+say(s.select_one('.sb')))))
    P.append(part('a','答案',answer(say(L.select_one('.lesson > .abox') or L.find('div',class_='abox',recursive=False),'ans'))))
    for n,li in enumerate(L.select('ol.prac > li'),1):
        P.append(part(f'p{n}',f'練習{n}',ptext([f'レンシュウモンダイ、{n}。']+say(li))))
    return P
def parts_items(d,head,label):
    P=[]
    for n,it in enumerate(d.select('.lesson > .item'),1):
        q=it.select_one('.pq'); qs=[re.sub(r'^\(?\d+\)?(バン)?[、.]?\s*','',x) if j==0 else x for j,x in enumerate(say(q))]
        sb=it.select_one('.sb'); r=[head%n]+[x for x in qs if x]
        for l in lines(sb): 
            t=yomi.line(l,'ans').strip('、')
            if t: r.append(t)
        ab=it.select_one('.abox')
        if ab: r.append(answer(say(ab,'ans')))
        P.append(part(f'k{n}',label%n,ptext(r)))
    return P
def mark(h,pat,ids):
    """pat に合う開始タグに、上から順に data-v を付ける"""
    it=iter(ids)
    def f(m):
        i=next(it,None); return m.group(0) if i is None else m.group(1)+f' data-v="{i}">'
    return re.sub(pat,f,h)
CRED='<p class="small vv-credit" style="margin:6px 0">音声：VOICEVOX:ずんだもん ／ VOICEVOX:もち子(cv 明日葉よもぎ)</p>\n'
def strip_old(h):
    h=re.sub(r'<!--lab-head-->.*?<!--/lab-head-->\n?','',h,flags=re.S); h=re.sub(r'<!--lab-->.*?<!--/lab-->\n?','',h,flags=re.S)
    h=re.sub(r' data-v="[^"]*"','',h); h=h.replace(CRED,''); return re.sub(r' data-star="[^"]*"','',h)
def frame(h,voice=None,stars=False,extra='',side=False):
    """全ページ共通の部品を入れる"""
    h=h.replace('<meta charset="utf-8">\n',f'<meta charset="utf-8">\n<!--lab-head--><script src="auth.js?v={V}"></script><script src="/guide.js"></script><link rel="stylesheet" href="lab.css?v={V}"><!--/lab-head-->\n',1)
    h=h.replace('<footer class="site-f"><div class="wrap">\n','<footer class="site-f"><div class="wrap">\n'+CRED,1)
    s=''
    if voice: s+='<script type="application/json" id="voice-data">'+json.dumps({"parts":voice,**({"side":1} if side else {})},ensure_ascii=False).replace('</','<\\/')+f'</script><script src="voice.js?v={V}" defer></script>'
    s+=extra+f'<script src="oni-sound.js?v={V}" defer></script>'
    if stars: s+=f'<script src="stars.js?v={V}"></script>'
    s+=f'<script src="ask-ai.js?v={V}" defer></script>'
    return h.replace('</body>','<!--lab-->'+s+'<!--/lab-->\n</body>',1)
VHEAD="""# 解説動画の一覧
# 動画のある例題は、行のいちばん右の｜のうしろに、動画の名前が入る（make_r2_video.bat が書きこむ）。
# 名前がない例題には、何も出ない。YouTubeのURLを貼っても使える。
# 動画の置き場所を変えるときは、「置き場所｜」のうしろのアドレスだけを直す。
"""
def video_list(MAN):
    """例題の一覧を videos.txt に書く。すでに貼ってあるURLは残す"""
    q=os.path.join(DOCS,'videos.txt'); old={}; memo=[]
    if os.path.exists(q):
        for l in open(q,encoding='utf-8-sig').read().splitlines():
            if l.startswith('#') or not l.strip(): continue
            a=l.split('｜'); old[a[0].strip()]=(a[-1].strip() if len(a)>1 else ''); 
            if len(a)<3: memo.append((a[0].strip(),l))
    o=[VHEAD.rstrip('\n')]; ids=set()
    for u in MAN:
        o+=['','# '+u['s']+'　'+u['name']]
        for e in u['ex']:
            i=e['f'][2:]; ids.add(i); o.append(f"{i}｜{u['name']} {e['no']} {e['t']}｜{old.get(i,'')}")
    o+=[l for i,l in memo if i not in ids]
    open(q,'w',encoding='utf-8-sig',newline='\r\n').write('\n'.join(o)+'\n')
def run():
    texts={}; MAN=[]; npart=0
    import importlib
    names={S['id']:S['name'] for S in SUBJECTS}
    for S in SUBJECTS:
        for ci,(ch,us) in enumerate(S['chapters'],1):
            for ui,(u,_) in enumerate(us,1):
                uid=f"{S['id']}-{ci}-{ui}"; f=os.path.join(DOCS,f'u-{uid}.html')
                if not os.path.exists(f): continue
                h=open(f,encoding='utf-8').read()
                ex=[dict(id=f'oni-{uid}-{i}'.lower(),f=f'e-{uid}-{i}',no=f'例題 {i}',t=html.unescape(t)) for i,t in re.findall(r'<a class="card" href="e-[^"]*-(\d+)\.html"><span class="lbadge">例題 \d+</span><strong>(.*?)</strong>',h)]
                MAN.append(dict(u=f'u-{uid}',s=S['name'],r=u,name=u,ex=ex))
    import nanmon; from collections import Counter
    NH=Counter(e['uid'] for e in nanmon.load()); HARD={x['f'] for m in MAN for x in m['ex'][len(m['ex'])-NH[m['u'][2:]]:]}   # 追加の難問（各単元の最後の例題）
    for p in sorted(glob.glob(os.path.join(DOCS,'*.html'))):
        f=os.path.basename(p)
        if f in('login.html','scores.html'): continue
        h=fixmath(strip_old(open(p,encoding='utf-8').read())); P=None; st=False; ex=''; side=False
        m=re.match(r'(e|a|c|ca|u)-(.+)\.html$',f)
        if m:
            k,uid=m.groups(); d=BeautifulSoup(h,'html.parser')
            if k=='e':
                side=f[:-5] in HARD   # 音声は voice1〜3 に置く
                P=parts_e(d,uid.split('-')[-1]); st=True; ex=f'<script src="video.js?v={V}" defer></script>'; ids=[x['id'] for x in P]
                h=mark(h,r'(<div class="qbox")>',['q']); h=mark(h,r'(<div class="bar")>(?=<h2>解き方)',['h'])
                h=mark(h,r'(<div class="step")>',[i for i in ids if i[0]=='s']); h=mark(h,r'(<div class="abox")>',['a'])
                a,b=h.split('<ol class="prac">'); h=a+'<ol class="prac">'+mark(b,r'(<li)>',[i for i in ids if i[0]=='p'])
            elif k=='a': P=parts_items(d,'レンシュウモンダイ'+uid.split('-')[-1]+'の%dバン。','練習問題 '+uid.split('-')[-1]+' (%d)'); st=True
            elif k=='ca': P=parts_items(d,'ショウマツモンダイの%dバン。','章末問題 (%d)')
            elif k=='c':
                L=d.select('ol.cl > li'); P=[part(f'p{n}',f'章末{n}',ptext([f'ショウマツモンダイ、モン{n}。']+say(li))) for n,li in enumerate(L,1)]
                a,b=h.split('<ol class="cl">'); depth=[0]; it=iter(P)
                def g(t):
                    if t.group(0) in('<ol>','<ul>'): depth[0]+=1
                    elif t.group(0) in('</ol>','</ul>'): depth[0]-=1
                    elif depth[0]==0:
                        q=next(it,None)
                        if q: return f'<li data-v="{q["id"]}">'
                    return t.group(0)
                h=a+'<ol class="cl">'+re.sub(r'</?[ou]l>|<li>',g,b)
            else: st=True
            if k in('a','ca'): h=mark(h,r'(<div class="item")>',[x['id'] for x in P])
            if P:
                if h.count(' data-v="')!=len(P): print('data-v の数がちがう',f,h.count(' data-v="'),len(P))
                for x in P: texts[x['h']]=x['text']; npart+=1
        if f=='index.html':
            top=open(os.path.join(HERE,'lab_top.html'),encoding='utf-8').read()
            h=re.sub(r'(<h2 class="sh">目次</h2>)',lambda m:'<!--lab-->'+top+'<!--/lab-->\n'+m.group(1),h,count=1)
            h=re.sub(r'(<p class="small">※「準備中」の単元は[^\n]*\n)',r'\1'+'<!--lab--><div id="progBox"></div><!--/lab-->\n',h,count=1)
            ex=f'<script src="range.js?v={V}" defer></script><script src="cal.js?v={V}" defer></script><script src="reco.js?v={V}" defer></script>'
            h=h.replace('<meta charset="utf-8">\n','<meta charset="utf-8">\n<!--lab-head--><link rel="manifest" href="manifest.webmanifest"><link rel="apple-touch-icon" href="apple-touch-icon.png"><meta name="theme-color" content="#b81f36"><!--/lab-head-->\n',1)
        elif f.startswith('subject-'): ex=f'<script src="reco.js?v={V}" defer></script>'
        elif f=='privacy.html':
            h=h.replace('<section class="bar navy"><h2>個人情報の取り扱い</h2>','<!--lab-->'+open(os.path.join(HERE,'lab_privacy.html'),encoding='utf-8').read()+'<!--/lab-->\n<section class="bar navy"><h2>個人情報の取り扱い</h2>',1)
        h=frame(h,P,st,ex,side)
        open(p,'w',encoding='utf-8').write(h)
    json.dump(texts,open(os.path.join(DOCS,'voice_texts.json'),'w',encoding='utf-8'),ensure_ascii=False)
    s=open(os.path.join(HERE,'lab_reco.js'),encoding='utf-8').read()
    open(os.path.join(DOCS,'reco.js'),'w',encoding='utf-8').write('var MAN='+json.dumps(MAN,ensure_ascii=False,separators=(',',':'))+';\n'+s)
    video_list(MAN)
    for n in('robots.txt','sitemap.xml'):
        q=os.path.join(DOCS,n); t=open(q,encoding='utf-8').read(); open(q,'w',encoding='utf-8').write(re.sub(r'https://example\.github\.io/suu-lab-oni',SITE_URL,t))
    print(len(MAN),'単元',sum(len(m['ex']) for m in MAN),'例題',npart,'部分',len(texts),'音声',sum(map(len,texts.values())),'文字'); 
    if yomi.UNK: print('読めない記号',yomi.UNK)
if __name__=='__main__': run()
