# -*- coding: utf-8 -*-
"""数ラボ鬼：HTML（数式は \\( \\) と \\[ \\]）を、VOICEVOX用の読み（漢字→カタカナ・数式→読み）に直す。
読み方の決まりは数ラボの台本と同じ。読みを直したいときは yomi_oni.json に「語: カタカナ」を足す。"""
import re, json, os, html
HERE=os.path.dirname(os.path.abspath(__file__))
OVR=json.load(open(os.path.join(HERE,"yomi_oni.json"),encoding="utf-8"))
_tok=None
def tok():
    global _tok
    if _tok is None:
        from sudachipy import Dictionary
        _tok=Dictionary().tokenizer()
    return _tok
# 1語だけのときの読み（数学での読み方）
TOKOV=dict(下='シタ',乗='ジョー',人='ヒト',他='ホカ',札='フダ',角='カク',底='テイ',四='ヨン',極='キョク',偽='ギ',球='キュー',扇形='オーギガタ',円='エン',中点='チューテン',正='セイ',正しく='タダシク',真='シン',空='クー',箱='ハコ',懸='ケン',閉='ヘイ',値='アタイ',枚='マイ',室='シツ',冪='ベキ',両端='リョータン',角形='カッケイ',半辺='ハンペン',下図='カズ',得='トク',繁='ハン',和='ワ',心='シン',正五='セイゴ',正多='セイタ',表し='アラワシ')
KAN=re.compile(r'[一-龥々〆]')
KATA=re.compile(r'[ァ-ヶー]')
READLOG={}
# ---------- 漢字→カタカナ ----------
DIG="ゼロ いち に さん よん ご ろく なな はち きゅう".split()
def lng(r):
    """漢語ののばす音（コウ・スウ など）を「ー」にする。VOICEVOXで自然にのびる"""
    r=re.sub(r'([オコソトノホモヨロゴゾドボポョ])ウ',r'\1ー',r); return re.sub(r'([ウクスツヌフムユルグズブプュ])ウ',r'\1ー',r)
OVR={k:(lng(v) if not re.search(r'[ぁ-ゖ]',v) else v) for k,v in OVR.items()}
_ov=sorted(OVR,key=len,reverse=True)
_ovre=re.compile("|".join(re.escape(w) for w in _ov))
def h2k(s): return "".join(chr(ord(c)+0x60) if 'ぁ'<=c<='ゖ' else c for c in s)
CNT=[(r'(?<![\d.])1本','イッポン'),(r'(?<![\d.])2本','ニホン'),(r'(?<![\d.])3本','サンボン'),(r'(?<![\d.])4本','ヨンホン'),(r'(?<![\d.])6本','ロッポン'),
 (r'(?<![\d.])1人','ヒトリ'),(r'(?<![\d.])2人','フタリ'),(r'(?<![\d.])4人','ヨニン'),(r'人(?=目)','ニン'),(r'(?<=\d)人','ニン'),(r'(?<=\d)本','ホン'),
 (r'(?<=\d)回','カイ'),(r'(?<=\d)個','コ'),(r'(?<=\d)通り','トオリ'),(r'(?<=\d)枚','マイ'),(r'(?<=\d)点','テン'),(r'(?<=\d)次','ジ'),(r'(?<=\d)乗','ジョウ'),
 (r'(?<=\d)倍','バイ'),(r'(?<=\d)桁','ケタ'),(r'(?<=\d)円','エン'),(r'(?<![\d.])1辺','イッペン'),(r'(?<![\d.])3辺','サンペン'),(r'(?<=\d)辺','ヘン'),(r'(?<=\d)番','バン'),(r'(?<=\d)組','クミ'),(r'(?<=\d)行','ギョウ'),(r'(?<=\d)列','レツ'),
 (r'(?<=\d)段','ダン'),(r'(?<=\d)歳','サイ'),(r'(?<=\d)分(?!の)','フン'),(r'(?<=\d)種','シュ'),(r'(?<=\d)角形','カッケイ'),(r'(?<=\d)色','ショク'),(r'(?<=\d)以上','イジョー'),(r'(?<=\d)年','ネン'),(r'(?<=\d)月','ガツ'),(r'(?<=\d)日','ニチ')]
# 数＋助数詞：1個→イッコ、10本→ジュッポン、4人→ヨニン のように、音が変わるものだけカタカナで書く
_D=['','イチ','ニ','サン','ヨン','ゴ','ロク','ナナ','ハチ','キュー']
def _nk(n):
    r=''
    if n>=1000: r+={1:'セン',3:'サンゼン',8:'ハッセン'}.get(n//1000,_D[n//1000]+'セン'); n%=1000
    if n>=100: r+={1:'ヒャク',3:'サンビャク',6:'ロッピャク',8:'ハッピャク'}.get(n//100,_D[n//100]+'ヒャク'); n%=100
    if n>=10: r+=('' if n//10==1 else _D[n//10])+'ジュー'; n%=10
    return r+_D[n]
_K=dict([(1,'イッ'),(6,'ロッ'),(8,'ハッ'),(10,'ジュッ'),(100,'ヒャッ')]); _S={k:v for k,v in _K.items() if k in(1,8,10)}
def _u(t,base,**x): return {k:v+base for k,v in t.items()}|{int(k[1:]):v for k,v in x.items()}
SND={'個':_u(_K,'コ'),'回':_u(_K,'カイ'),'本':_u(_K,'ポン',_3='サンボン',_1000='センボン'),'点':_u(_S,'テン'),'種類':_u(_S,'シュルイ'),'周':_u(_S,'シュー'),'色':_u(_S,'ショク'),
 '辺':_u(_K,'ペン',_3='サンペン'),'歩':_u(_K,'ポ',_3='サンポ'),'分':_u(_K,'プン',_3='サンプン',_4='ヨンプン'),'冊':_u(_S,'サツ'),'桁':{10:'ジュッケタ'},'円':{4:'ヨエン'},'人':{4:'ヨニン'},'次':{4:'ヨンジ'},'直線':{1:'イッチョクセン'}}
WHOLE={('人',1):'ヒトリ',('人',2):'フタリ',('通り',1):'ヒトトオリ',('通り',2):'フタトオリ',('桁',1):'ヒトケタ',('桁',2):'フタケタ',('組',1):'ヒトクミ',('組',2):'フタクミ',('箱',1):'ヒトハコ',('箱',2):'フタハコ',('部屋',1):'ヒトヘヤ',('部屋',2):'フタヘヤ',('袋',1):'ヒトフクロ'}
_SND=re.compile(r'(?<![\d.,])(\d{1,4}) ?(種類|直線|通り|部屋|個|回(?!転|り|す(?!る)|し)|本(?!当|数)|点(?!数|差)|周(?!期|り|の長)|色|辺|歩|分(?![のの布子母割数散点岐解配])|冊|桁|円(?![周形錐柱板環の]|[Oオ])|人(?!数|目)|次(?![のにはを数第])|組(?![みの合立])|箱(?!ひ)|袋)')
def _snd(m):
    n=int(m.group(1)); u=m.group(2)
    if (u,n) in WHOLE: return WHOLE[u,n]
    t=SND.get(u,{})
    for b in(1000,100,10):
        if n%b==0 and n and b in t and n%(b*10): return (_nk(n-b) if False else _nk(n)[:-{1000:2,100:3,10:3}[b]]+ {1000:'',100:'',10:''}[b])+t[b] if _nk(n).endswith({1000:'セン',100:'ヒャク',10:'ジュー'}[b]) else m.group(0)
    if n%10 in t and n%10: return _nk(n-n%10)+t[n%10]
    return m.group(0)
def kana(s):
    """日本語の文：漢字を含む語だけカタカナに直す。ひらがな・記号はそのまま"""
    if not KAN.search(s): return s
    s=re.sub(r'(?<=\d) (?=[一-龥])','',s)
    s=re.sub(r'(?<=[ぁ-ゖ])数(?=[はがをにもの、。・]|$)','カズ',s); s=re.sub(r'(?<=\d)対(?=\d)','タイ',s); s=re.sub(r'(?<=[ァ-ヶー]) ?上に(?=ある|あり)','ジョーに',s)
    s=re.sub(r'(?<![一-龥])表(?=が|の出|の回数|の枚数|なら)','オモテ',s); s=re.sub(r'(?<=\d)次(?=[のはに])','ジ',s); s=_SND.sub(_snd,s)
    s=_ovre.sub(lambda m:OVR[m.group(0)],s)
    for a,b in CNT: s=re.sub(a,b,s)
    if not KAN.search(s): return s
    out=[]; last=None
    for m in tok().tokenize(s):
        w=m.surface()
        if KAN.search(w):
            r=TOKOV.get(w) or m.reading_form()
            if w=='間' and r=='マ': r='アイダ'
            if w=='進' and r=='ススム': r='シン'
            if not r or KAN.search(r) or r=='キゴウ': r=w
            READLOG.setdefault((w,r),[0,s])[0]+=1
            if m.part_of_speech()[0] in('名詞','接尾辞','接頭辞','形状詞'): r=lng(r)
            out.append(r); last=m
        else:
            # 囲ま＋れ＋た のように続く語は、カタカナに続けて1つの語にする
            if last is not None and last.part_of_speech()[0]=='動詞' and m.dictionary_form() in('れる','られる','せる','させる'): w=h2k(w)
            else: last=None
            out.append(w)
    return "".join(out)
# ---------- 数式の読み ----------
LET=dict(a='エー',b='ビー',c='シー',d='ディー',e='イー',f='エフ',g='ジー',h='エイチ',i='アイ',j='ジェー',k='ケー',l='エル',m='エム',n='エヌ',o='オー',p='ピー',q='キュー',r='アール',s='エス',t='ティー',u='ユー',v='ブイ',w='ダブリュー',x='エックス',y='ワイ',z='ゼット')
GRK=dict(alpha='アルファ',beta='ベータ',gamma='ガンマ',delta='デルタ',theta='シータ',pi='パイ',omega='オメガ',sigma='シグマ',mu='ミュー',phi='ファイ',varphi='ファイ',lam='ラムダ',lambda_='ラムダ',epsilon='イプシロン',rho='ロー',ell='エル',Sigma='シグマ',Delta='デルタ',varnothing='クーシューゴー',emptyset='クーシューゴー',infty='ムゲンダイ',Omega='オメガ')
GRK['lambda']='ラムダ'
FUN=dict(sin='サイン',cos='コサイン',tan='タンジェント',cot='コタンジェント',log='ログ',ln='ログ',max='さいだいち',min='サイショーチ',arg='ヘンカク',gcd='サイダイコーヤクスー',lim='リミット')
POW={2:'にじょう',3:'さんじょう',4:'よんじょう',5:'ごじょう',6:'ろくじょう',7:'ななじょう',8:'はちじょう',9:'きゅうじょう',10:'じゅうじょう'}
BIN={'+':'たす','-':'ひく','\\times':'かける','\\cdot':'かける','\\div':'わる','\\pm':'プラスマイナス','\\mp':'マイナスプラス'}
REL={'=':'=','<':'<','>':'>','\\leqq':'<=','\\le':'<=','\\leq':'<=','\\geqq':'>=','\\ge':'>=','\\geq':'>=','\\neq':'ne','\\ne':'ne','\\fallingdotseq':'ap','\\approx':'ap','\\equiv':'eqv','\\sim':'sim','\\perp':'perp','\\parallel':'para','\\in':'in','\\ni':'ni','\\subset':'sub','\\supset':'sup','\\to':'to','\\nearrow':'up','\\searrow':'dn'}
ARW={'\\Rightarrow':'ならば','\\Longrightarrow':'ならば','\\implies':'ならば','\\iff':'どうち','\\Leftrightarrow':'どうち','\\Longleftrightarrow':'どうち','\\land':'かつ','\\therefore':'よって','\\because':'なぜなら'}
SKIP={'\\left','\\right','\\big','\\Big','\\bigl','\\bigr','\\Bigl','\\Bigr','\\displaystyle','\\textstyle','\\limits','\\!','\\hline','\\bigg','\\Bigg','\\nolimits'}
SPC={'\\,','\\;','\\:','~'}
SEP={'\\ ','\\quad','\\qquad',',','、','\\\\','，'}
TK=re.compile(r'\\[a-zA-Z]+|\\.|\d+(?:\{,\}\d{3})*(?:\.\d+)?|[a-zA-Z]|\s+|.',re.S)
MARU=dict(zip('①②③④⑤⑥⑦⑧','マルイチ マルニ マルサン マルヨン マルゴ マルロク マルナナ マルハチ'.split()))
class ParseErr(Exception): pass
UNK={}
def num(s):
    s=s.replace('{,}','')
    if '.' in s:
        a,b=s.split('.'); return ('ゼロ' if a=='0' else a)+'てん'+"".join(DIG[int(c)] for c in b)
    return 'ゼロ' if s=='0' else s
SIMPLE=re.compile(r'^(?:マイナス)?\d+$|^(?:マイナス)?[ァ-ヶー]{1,6}$')
def lex(s):
    s=html.unescape(s); return [t for t in TK.findall(s) if not t.isspace()]
class P:
    def __init__(self,toks): self.t=toks; self.i=0
    def pk(self,k=0): return self.t[self.i+k] if self.i+k<len(self.t) else None
    def nx(self): x=self.pk(); self.i+=1; return x
    def skip(self):
        while self.pk() in SKIP or self.pk() in SPC:
            q=self.nx()
            if q in('\\left','\\right') and self.pk()=='.': self.nx()
    def group(self):
        """直後の引数（{...} か1文字）のトークン列"""
        self.skip()
        if self.pk()=='{':
            d=0; st=self.i+1
            while self.i<len(self.t):
                x=self.nx()
                if x=='{': d+=1
                elif x=='}':
                    d-=1
                    if d==0: return self.t[st:self.i-1]
            return self.t[st:]
        x=self.nx()
        if x is None: return []
        if x.isdigit() and len(x)>1: self.i-=1; self.t[self.i]=x[1:]; return [x[0]]
        if x in('\\sqrt','\\vec','\\overline','\\bar','\\mathrm','\\text','\\hat'): return [x,'{']+self.group()+['}']
        if x in('\\frac','\\dfrac','\\tfrac'): return [x,'{']+self.group()+['}','{']+self.group()+['}']
        return [x]
    def opt(self):
        if self.pk()=='[':
            self.nx(); r=[]
            while self.pk() not in(None,']'): r.append(self.nx())
            self.nx(); return r
        return None
    def until(self,close,openc):
        d=0; r=[]
        while self.i<len(self.t):
            x=self.nx()
            if x==openc: d+=1
            elif x==close:
                if d==0: break
                d-=1
            r.append(x)
        while r and r[-1] in('\\right','\\bigr','\\Bigr','\\big','\\Big','\\bigg'): r.pop()
        return r
def grpstr(t): return "".join(t)
def power(e):
    g=grpstr(e)
    if g=="'" or g=='\\prime': return 'ダッシュ'
    if g in('\\circ',): return 'ド'
    if g=='c': return 'の、シージョウ'
    r=rd(e)
    if re.fullmatch(r'\d+',g): return 'の、'+POW.get(int(g),g+'じょう')
    if len(e)==1 or SIMPLE.match(r): return 'の、'+r+'じょう'
    return 'の、'+r.strip('、')+'、じょう'
def sub(b,e):
    r=rd(e); g=grpstr(e)
    if ',' in g: return b+'、ソエジ、'+r+'、'
    if re.fullmatch(r'\d+|[a-zA-Z]|\d*[a-zA-Z]|\\[a-z]+|\\mathrm\{\w+\}|[a-zA-Z]{2,4}',g): return b+r
    return b+'、ソエジ、'+r.strip('、')+'、'
def isletters(s): return re.fullmatch(r"[A-Z']+",s)
def atom(p,fn=False):
    """因子1つを読む"""
    p.skip(); st=p.i; x=p.nx()
    if x is None: return ''
    out=None
    if x=='_':
        return rd(p.group())
    if x=='^':
        return power(p.group())
    if re.match(r'\d',x): out=num(x)
    elif x in("'",): return 'ダッシュ'
    elif re.match(r'[a-zA-Z]$',x):
        if x=='d' and p.pk() and (re.match(r'[a-zA-Z]$',p.pk()) or p.pk()=='\\theta'): return '、ディー'+atom(p)+'、'
        out=LET[x.lower()]
        nxt=p.pk()
        while p.pk()=="'": p.nx(); out+='ダッシュ'
    elif x=='{':
        p.i-=1; g=p.group()
        if not g:   # {}_nC_r
            if p.pk()=='_':
                p.nx(); a=rd(p.group()); return a
            return ''
        out=rd(g)
    elif x in('(','[','\\{','\\lfloor'):
        c={'(':')','[':']','\\{':'\\}','\\lfloor':'\\rfloor'}[x]; g=p.until(c,x) if c!=')' else _paren(p)
        k='ガウスキゴウ' if x=='\\lfloor' else ('シューゴー' if x=='\\{' and '\\mid' in g else 'かっこ')
        if x=='(' and any(y in REL for y in g): k=''
        if x=='(' and len(g)==1 and g[0].isdigit() and p.pk() not in('^',) and (st<1 or p.t[st-1] in BIN or p.t[st-1] in REL or p.t[st-1]=='\\left'): return num(g[0])
        out=k+'、'+rd(g).strip('、')+'、'
        p.skip()
        if p.pk() in('^','_') or fn: pass
        if x=='[' and p.pk()=='_' :   # 定積分の [F]_a^b
            p.nx(); lo=rd(p.group()); 
            hi=''
            if p.pk()=='^': p.nx(); hi=rd(p.group())
            return out+lo+'から'+hi+'まで、'
    elif x=='|':
        g=[]; d=0
        while p.i<len(p.t):
            y=p.nx()
            if y=='|' and d==0: break
            if y=='{': d+=1
            if y=='}': d-=1
            g.append(y)
        while g and g[-1] in('\\right','\\bigr','\\Bigr','\\big','\\Big'): g.pop()
        out='ぜったいち、'+rd(g).strip('、')+'、ぜったいち'
    elif x in('\\dfrac','\\frac','\\tfrac'):
        a=p.group(); b=p.group(); n=rd(a).strip('、'); d=rd(b).strip('、')
        if grpstr(a)=='d' and grpstr(b)in('dx','dt','d\\theta','dy'): return 'ディー'+d.replace('ディー','')+'ブンのディー、'
        if SIMPLE.match(d) and SIMPLE.match(n): out=d+'ブンの'+n
        elif SIMPLE.match(d): out=d+'ブンの、'+n+'、'
        else: out='、'+d+'、ブンの、'+n+'、'
        p.skip()
        if p.pk()=='^': pass
    elif x=='\\sqrt':
        o=p.opt(); g=p.group(); r=rd(g).strip('、')
        k='ルート' if not o else {'3':'サンジョウコン','4':'ヨンジョウコン'}.get(grpstr(o),rd(o)+'じょうコン')
        out=k+(r if SIMPLE.match(r) else '、'+r+'、')
    elif x in('\\vec','\\overrightarrow'): out='ベクトル'+rd(p.group()).strip('、')
    elif x=='\\overline' or x=='\\bar':
        g=p.group(); s=grpstr(g); r=rd(g)
        out=r if isletters(s) and len(s)>1 else r.strip('、')+'バー'
    elif x=='\\hat': out=rd(p.group())+'ハット'
    elif x=='\\dot': return rd(p.group())
    elif x=='\\overset':
        a=p.group(); b=p.group(); out=('コ、' if grpstr(a)=='\\frown' else '')+rd(b)
    elif x in('\\text','\\mathrm','\\textbf','\\mbox','\\operatorname'):
        g=p.group(); s=grpstr(g).replace('\\','')
        U={'g':'グラム','kg':'キログラム','cm':'センチメートル','m':'メートル','km':'キロメートル','rad':'ラジアン','m2':'ヘーホーメートル','Cov':'キョーブンサン','cov':'キョーブンサン','L':'リットル'}.get(s.strip(' ()（）'))
        if U: return U
        out=line(s) if x!='\\mathrm' or KAN.search(s) else rd(g)
        if x=='\\text' : return out if not KAN.search(s) and re.fullmatch(r'[ぁ-んァ-ヶー]+',s) else out
    elif x=='*': return 'ホシ'
    elif x in '↘↗✓\x07-': return {'↘':'ゲンショー','↗':'ゾウカ'}.get(x,'')
    elif x=='\\boxed': return rd(p.group())
    elif x=='\\triangle': out='サンカクケイ、'+letters(p)
    elif x=='\\angle': out='カク、'+letters(p)
    elif x=='\\%' or x=='%': return 'パーセント'
    elif x=='\\circ': return 'ド'
    elif x in('\\cdots','\\ldots','\\dots','…'): return '、イカクリカエシ、'
    elif x in('\\sum','\\int','\\lim','\\prod','\\max','\\min'):
        lo=hi=None
        while p.pk() in('_','^') or p.pk() in SKIP:
            y=p.nx()
            if y=='_': lo=p.group()
            elif y=='^': hi=p.group()
        if x=='\\lim': return 'リミット、'+(rdlim(lo) if lo else '')
        if x in('\\max','\\min'): return FUN[x[1:]]+('、'+rd(lo) if lo else '')
        w={'\\sum':'シグマ、','\\int':'インテグラル、','\\prod':'ソージョー、'}[x]
        if lo: w+=rd(lo).strip('、')+'から'+(rd(hi).strip('、')+'まで' if hi else '')+'、'
        return w
    elif x[1:] in FUN:
        nm=FUN[x[1:]]; pw=''
        base=None
        while p.pk() in('_','^') or p.pk() in SPC:
            y=p.nx()
            if y=='_': base=rd(p.group()).strip('、')
            elif y=='^': pw=power(p.group())
        if x in('\\log','\\ln'):
            nm+='、'+('てい'+base+'の、' if base else '')
            return nm+(pw+'、' if pw else '')
        return nm+(pw+'、' if pw else '')
    elif x[1:] in GRK: out=GRK[x[1:]]
    elif x=='\\mid': return '、タダシ、'
    elif x in('\\cap',): return 'かつ'
    elif x in('\\cup',): return 'または'
    elif x=='!': return 'のカイジョウ'
    elif x==':' : return 'タイ'
    elif x=='∶': return 'タイ'
    elif x=='/': return 'わる'
    elif x==';': return '、'
    elif x in('\\pmod','\\bmod'):
        return '、ホー、'+rd(p.group()).strip('、')
    elif x=='\\lt': return '<'
    elif x in('}',')',']','&','\\}','\\rfloor','.','。','·','\\frown'): return ''
    elif x in('①','②','③','④','⑤','⑥','⑦','⑧'): return MARU[x]
    elif x in '○×△—–−←→↑↓': return {'−':'マイナス','→':'から','△':'サンカクケイ'}.get(x,'')
    elif ord(x[0])>0x2e80 or x in '“”「」（）': 
        s=x
        while p.pk() and (ord(p.pk()[0])>0x2e80): s+=p.nx()
        return kana(s)
    else:
        UNK[x]=UNK.get(x,0)+1; return ''
    # 添字・累乗
    while True:
        while p.pk() in SPC or p.pk() in SKIP and p.pk() in('\\!',): p.nx()
        y=p.pk()
        if y=='_': p.nx(); out=sub(out,p.group())
        elif y=='^':
            p.nx(); q=power(p.group())
            out=(out if q in('ド','ダッシュ') else out.rstrip('、')+('、' if out.endswith('、') else ''))+q
        elif y=="'": p.nx(); out+='ダッシュ'
        elif y=='!': p.nx(); out+='のカイジョウ'
        else: break
    return out
def _paren(p):
    d=0;r=[]
    while p.i<len(p.t):
        x=p.nx()
        if x in('(','['): d+=1
        elif x in(')',']'):
            if d==0: break
            d-=1
        r.append(x)
    while r and r[-1] in('\\right','\\bigr','\\Bigr','\\big','\\Big','\\bigg'): r.pop()
    return r
def letters(p):
    s=''
    while p.pk() and (re.match(r"[A-Z']$",p.pk()) or p.pk()=='\\mathrm'):
        x=p.nx()
        if x=='\\mathrm': s+=rd(p.group())
        elif x=="'": s+='ダッシュ'
        else: s+=LET[x.lower()]
    return s
def rdlim(t):
    s=split(t,{'\\to'})
    if len(s)==2:
        g=grpstr(s[1]); m=re.fullmatch(r'(.*?)\^?\{?([+-])(?:0)?\}?',g)
        r=rd(s[1])
        if re.fullmatch(r'[+-]0',g): r='ゼロのプラスガワ' if g[0]=='+' else 'ゼロのマイナスガワ'
        elif re.fullmatch(r'.+[+-]0',g): r=rd(s[1][:-2])+('のプラスガワ' if s[1][-2]=='+' else 'のマイナスガワ')
        return rd(s[0])+'が、'+r+'にチカヅクとき、'
    return rd(t)+'、'
def split(t,seps):
    """括弧の外にある区切りで分ける"""
    r=[[]]; d=0
    for x in t:
        if x in('{','(','[','\\{'): d+=1
        elif x in('}',')',']','\\}'): d=max(0,d-1)
        if d==0 and x in seps: r.append([])
        else: r[-1].append(x)
    return r
def rdexpr(t):
    """関係記号を含まない式"""
    p=P(list(t)); out=''; prevop=True
    while p.i<len(p.t):
        p.skip(); x=p.pk()
        if x is None: break
        if x in BIN:
            p.nx()
            if x in('+','-') and prevop: out+=('マイナス' if x=='-' else '')
            else:
                out=out.rstrip() + BIN[x]
            prevop=True; continue
        if x in ('\\cap','\\cup'): p.nx(); out+='かつ' if x=='\\cap' else 'または'; prevop=True; continue
        if x in (':',"∶"): p.nx(); out+='タイ'; prevop=True; continue
        a=atom(p)
        # 数字がならんだときは区切る
        if out and re.search(r'\d$',out) and re.match(r'\d',a): out+='、'
        out+=a; prevop=a.endswith('、') and a[:3] in('シグマ','インテ','リミッ') or a in('、イカクリカエシ、',) and False
        if a=='': prevop=prevop
    return clean(out)
def clean(s):
    s=re.sub(r'、{2,}','、',s); s=re.sub(r'、(?=[。\n）」])','',s); s=re.sub(r'(?<=[。\n（「])、','',s); s=re.sub(r'[ 　]+','',s)
    return s
def relsplit(t):
    parts=[[]]; ops=[]; d=0; i=0
    for x in t:
        if x in('{','(','[','\\{'): d+=1
        elif x in('}',')',']','\\}'): d=max(0,d-1)
        if d==0 and x in REL: ops.append(REL[x]); parts.append([])
        else: parts[-1].append(x)
    return parts,ops
def between(S,ops):
        a,x,b=S; lo=a+('イジョー' if ops[0]=='<=' else 'よりオオキク、'); 
        if ops[0]=='<=': hi=b+('イカ' if ops[1]=='<=' else 'ミマン')
        else: hi=b+('イカ' if ops[1]=='<=' else 'よりチイサイ')
        return x+'が、'+lo+('、' if ops[0]=='<=' else '')+hi
MODE='step'     # step=イコールでつなぐ / ans=「は、…。これをケイサンして、…」
def rel(t):
    global MODE
    parts,ops=relsplit(t)
    if not ops: return rdexpr(t)
    R=[rdexpr(q) for q in parts]; S=[r.strip('、') for r in R]
    m=None
    if 'eqv' in ops and len(ops)==1:
        b=re.split(r'、ホー、',S[1]); return S[0]+'と、'+b[0]+'は、'+(b[1]+'をホーとして、' if len(b)>1 else '')+'ゴードー'
    if all(o in('=',) for o in ops):
        if MODE=='ans' and S[0]:
            if len(ops)==1: return S[0]+'は、'+S[1]
            return S[0]+'は、'+S[1]+'。\nこれをケイサンして、'+S[-1]
        return '、イコール、'.join(S).strip('、') if S[0] else 'イコール、'+'、イコール、'.join(S[1:])
    if '=' in ops:
        G=[S[0]]; O=[]
        for o,b in zip(ops,S[1:]):
            if o=='=': G[-1]+='、イコール、'+b
            else: O.append(o); G.append(b)
        S=G; ops=O
    if len(ops)==2 and set(ops)<={'>','>='}:
        S=S[::-1]; ops=[{'>':'<','>=':'<='}[o] for o in ops[::-1]]
    if len(ops)==2 and set(ops)<={'<','<='}: return between(S,ops)
    if len(ops)>2 and set(ops)<={'<','<=','>','>='}:
        return S[0]+''.join('、'+{'<':'ショーナリ','<=':'ショーナリイコール','>':'ダイナリ','>=':'ダイナリイコール'}[o]+'、'+b for o,b in zip(ops,S[1:]))
    out=S[0]; first=True
    for o,b in zip(ops,S[1:]):
        g='が、' if first else '、'
        if o=='=': out+='、イコール、'+b
        elif o=='<': out+=g+b+'よりチイサイ'
        elif o=='>': out+=g+b+'よりオオキイ'
        elif o=='<=': out+=g+b+'イカ'
        elif o=='>=': out+=g+b+'イジョー'
        elif o=='ne': out+='ノットイコール'+b
        elif o=='ap': out+='、ヤク、'+b
        elif o=='sim': out+='ソージ、'+b
        elif o=='perp': out+='、スイチョク、'+b
        elif o=='para': out+='、ヘイコー、'+b
        elif o=='in': out+='は、'+b+'のヨウソ'
        elif o=='sub': out+='は、'+b+'にフクマレル'
        elif o=='sup': out+='は、'+b+'をフクム'
        elif o=='to': out+=('が、' if first else 'から、')+b+('にチカヅク' if first and re.search(r'ゼロ$|ムゲンダイ$|\d$',b) else '') if (first and re.search(r'ゼロ$|ムゲンダイ$|\d$',b)) else 'から'+b
        elif o=='eqv': out+='、ゴードー、'+re.sub('、ホー、','、ホーは、',b)
        elif o=='up': out+='、ゾウカ、'+b
        elif o=='dn': out+='、ゲンショー、'+b
        first=o in('to',) and False
    return out
ENV=re.compile(r'\\begin\{(aligned|cases|array|matrix|pmatrix|vmatrix|align\*?|gathered)\}(?:\{[^{}]*\})?(.*?)\\end\{\1\}',re.S)
def envsub(s):
    def f(m):
        rows=[r for r in re.split(r'\\\\(?:\[[^\]]*\])?',m.group(2)) if r.strip()]
        if m.group(1)=='cases': return ' \\quad '+' \\land '.join(re.sub(r'&',' \\\\quad ',r) for r in rows)+' \\quad '
        if m.group(1) in('array','matrix','pmatrix','vmatrix'): return ' \\quad '.join(r.replace('&',' \\quad ') for r in rows)
        # aligned：= で始まる行は前の行につなげる
        out=''
        for r in rows:
            q=re.sub(r'(?<!\\)&','',r).strip()
            out+=(' ' if re.match(r'(?:\\quad|\\ |\s)*(?:=|<|>|\\leqq|\\geqq|\+|-|\\Rightarrow|\\iff)',q) else ' \\\\ ')+q if out else q
        return out
    for _ in range(3): s=ENV.sub(f,s)
    return s
_ARW=set(ARW)
def rd(t):
    """トークン列→読み。区切り（, \\quad など）と矢印（⇒）で分けてつなぐ"""
    if isinstance(t,str): t=lex(envsub(t))
    res=''; cur=[]; d=0; segs=[]
    seps={',','，','、','\\quad','\\qquad','\\\\','\\ ','，'}
    for k,x in enumerate(t):
        if x in('{','(','[','\\{'): d+=1
        elif x in('}',')',']','\\}'): d=max(0,d-1)
        if d==0 and x in seps: segs.append((cur,'\n' if x=='\\\\' else '、')); cur=[]
        elif d==0 and x in ARW: segs.append((cur,ARW[x])); cur=[]
        else: cur.append(x)
    segs.append((cur,''))
    # 「\ 」だけの区切りは、前後が演算・関係記号のときはつなげる
    j=[]
    for c,s in segs:
        if j and j[-1][1]=='、' and (c and (c[0] in REL or c[0] in('+','\\times','\\cdot','\\pm')) or (j[-1][0] and (j[-1][0][-1] in REL or j[-1][0][-1] in BIN))): j[-1]=(j[-1][0]+c,s)
        else: j.append((c,s))
    for c,s in j:
        g=grpstr(c)
        m=re.fullmatch(r'\((\d+)\)(.*)',g,re.S) if d==0 else None
        if m and len(m.group(1))==1 and len(j)>1 and len(c)==3: res+=m.group(1)+'バン、'; continue
        r=rel(c) if c else ''
        if s in('、','\n',''): res+=r+(s if r or s=='\n' else '')
        else: res+=r+('、' if r else '')+s+'、'
    return clean(res)
def math(s,mode='step'):
    global MODE
    MODE=mode; s=html.unescape(s)
    if s.strip() in BIN: return BIN[s.strip()]
    if s.strip()=='=': return 'イコール'
    s=re.sub(r'\\cdots\s*(\\text\{)?(?:\(|（)?(?=[①-⑧])',r'\\quad \1',s)
    s=re.sub(r'^\s*([a-zA-Z])\s*:\s*(?=(?:-?\d+(?:\.\d+)?\s*,(?:\\ |\\,|\s)*)+-?\d)',r'\1\\quad ',s)
    s=re.sub(r'(\d*\\pi)\s*/\s*(\d+)',r'\\dfrac{\1}{\2}',s)
    s=re.sub(r'\\Bigl|\\Bigr|\\bigl|\\bigr|\\Big|\\big|\\displaystyle|\\!','',s)
    return rd(s).strip('、')
def rdtext(s): return clean(kana(s))
# ---------- 地の文に書かれた数式（tanθ、a^x+a^(-x)、x²+1 など）を \( \) に直す ----------
GR={'α':'alpha','β':'beta','γ':'gamma','θ':'theta','π':'pi','ω':'omega','Σ':'Sigma','∞':'infty'}
SUPS=str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹ⁿ','0123456789n'); SUBS=str.maketrans('₀₁₂₃₄₅₆₇₈₉','0123456789')
PLAIN=re.compile(r"(?<![A-Za-z\\])[A-Za-z0-9.α-ωΣ√∞°⁰¹²³⁴-⁹ⁿ₀-₉'^_{}()+\-−=<>≤≥≦≧|!·×÷/:∶]+")
def p2t(x):
    x=x.replace('−','-').replace('nCk','{}_nC_k')
    x=re.sub('[⁰¹²³⁴-⁹ⁿ]+',lambda m:'^{'+m.group(0).translate(SUPS)+'}',x); x=re.sub('[₀-₉]+',lambda m:'_{'+m.group(0).translate(SUBS)+'}',x)
    x=re.sub(r'\ba\((n\+1|n)\)',r'a_{\1}',x)
    x=re.sub(r'\^\(([^()]*)\)',r'^{\1}',x)
    x=re.sub(r'√\(((?:[^()]|\([^()]*\))*)\)',r'\\sqrt{\1}',x); x=re.sub(r'√(ab|\d+|[a-z])',r'\\sqrt{\1}',x)
    x=re.sub(r'\(((?:[^()]|\([^()]*\))*)\)/\(((?:[^()]|\([^()]*\))*)\)',r'\\dfrac{\1}{\2}',x)
    x=re.sub(r'([A-Za-z0-9]+)/\(((?:[^()]|\([^()]*\))*)\)',r'\\dfrac{\1}{\2}',x)
    x=re.sub(r'([A-Za-z0-9π]+)/([A-Za-z0-9]+)',r'\\dfrac{\1}{\2}',x)
    x=re.sub(r'(?<![A-Za-z\\])(sin|cos|tan|log)',r'\\\1 ',x); x=re.sub(r'(?<=[α-ω])(sin|cos|tan)',r'\\\1 ',x)
    for a,b in {'≤':'\\leqq ','≦':'\\leqq ','≥':'\\geqq ','≧':'\\geqq ','·':'\\cdot ','×':'\\times ','÷':'\\div ','°':'^{\\circ}','√':'\\text{ルート}'}.items(): x=x.replace(a,b)
    for a,b in GR.items(): x=x.replace(a,'\\'+b+' ')
    return x
def plainfix(s):
    """数式の外側だけを直す"""
    if not re.search(r'[α-ωΣ√∞°²³ⁿ₀-₉^_+=<>≤≥|!·÷/:∶]|[A-Za-z]-[A-Z]',s): return s
    def one(t):
        t=t.replace('m/s','メートルまいびょう').replace('ON/OFF','オンオフ')
        t=re.sub(r"(?<=[A-Z'])-(?=[A-Z])",'',t)
        def g(m):
            x=m.group(0); pre=suf=''
            while x and x[0] in ')}.:': pre+=x[0]; x=x[1:]
            while x and (x[-1] in '.:({' or (x[-1]==')' and x.count(')')>x.count('('))): suf=x[-1]+suf; x=x[:-1]
            if x.count('(')!=x.count(')') or not re.search(r'[α-ωΣ√∞°²³ⁿ₀-₉^_+=<>≤≥|!·×÷/:]|\d-|-[\da-z]',x) or not re.search(r'[A-Za-z0-9α-ωΣ√∞]',x): return m.group(0)
            if x[0] in '÷×+=': return m.group(0) if len(x)<2 else pre+{'÷':'わる','×':'かける','+':'たす','=':'イコール'}[x[0]]+'\\('+p2t(x[1:])+'\\)'+suf
            return pre+'\\('+p2t(x)+'\\)'+suf
        return PLAIN.sub(g,t)
    out='';pos=0
    for m in SEG.finditer(s): out+=one(s[pos:m.start()])+m.group(0); pos=m.end()
    return out+one(s[pos:])
SEG=re.compile(r'\\\((.+?)\\\)|\\\[(.+?)\\\]',re.S)
def line(s,mode='step'):
    """数式まじりの1行を読みに直す"""
    s=plainfix(html.unescape(s)); parts=[]; pos=0; ms=[]
    s=re.sub(r'\\\((\d+)\\\)\s*(?=(?:本|個|人|回|通り|枚|点|次|倍|桁|円|辺|番|組|行|列|段|種|角形|以上|以下|年|日|進|つ|冊|箱|題|問|色|等|分|時間|ページ|匹|台|セット|乗|チーム|グループ|席|班|脚|群|杯|％|%))',r'\1',s)
    s=re.sub(r'(?<=[^\s\d(（、。=＝:：])\s*[−-]\s*(?=[^\s\dA-Za-z\\)）])','ひく',re.sub(r'△','サンカクケイ、',s)) if not SEG.search(s) else s.replace('△','サンカクケイ、')
    for m in SEG.finditer(s):
        parts.append(s[pos:m.start()]); ms.append(m.group(1) or m.group(2)); pos=m.end()
    parts.append(s[pos:])
    # 日本語は、数式のところに目印を入れてから漢字を直す（前後のつながりを見るため）
    out=''
    for i,t in enumerate(parts):
        prev=ms[i-1] if i>0 else ''
        t2=t.strip()
        t2=re.sub(r'^\((\d+)\)\s*',r'\1バン、',t2) if i==0 else re.sub(r'\((\d)\)',r'\1バン、',t2)
        if prev:
            for a,b in AFTER:
                if re.match(a,t2): t2=re.sub(a,b,t2,count=1); break
        t2=re.sub(r'\s*[,，]\s*','、',t2)
        t2=re.sub(r"(?<![A-Za-z])([A-Za-z]{1,8})('*)(?![A-Za-z])",lambda m:"".join(LET[c.lower()] for c in m.group(1))+'ダッシュ'*len(m.group(2)),t2)
        t2=re.sub(r'(?<![\d.])0(?![\d.])','ゼロ',t2); t2=re.sub(r'(?<![\d.])\d+\.\d+',lambda m:num(m.group(0)),t2)
        out+=kana(t2)
        if i<len(ms):
            r=math(ms[i],mode)
            out+=('' if not out or out[-1] in '、。（「\n' else '、')+r
            nx=parts[i+1].strip()
            if nx and nx[0] not in '、。）」' : out+='' if re.match(r'^[ぁ-んァ-ヶー]',nx) and not KAN.match(nx) and nx[0] in 'はがをにでとのもや' else '、'
    for k_,v_ in MARU.items(): out=out.replace(k_,v_+'、')
    out=re.sub(r'(?<![\w])[+＋](?=\d)|(?<=[ぁ-んァ-ヶ])[+＋](?=\d)','プラス',out).replace('±','プラスマイナス').replace('=','、イコール、')
    out=out.replace('→','から').replace('⇔','どうち').replace('⇒','ならば').replace('＝','イコール').replace('＋','たす').replace('×','かける').replace('−','マイナス').replace('≠','ノットイコール').replace('≧','イジョー、').replace('≦','イカ、')
    for a,b in {'↘':'ゲンショー','↗':'ゾウカ','½':'2ブンの1、','x̄':'エックスバー','エックス̄':'エックスバー','ȳ':'ワイバー',"'":'ダッシュ','\n.':'\n','-':'','÷':'わる','／':'わる','√':'ルート','>':'ダイナリ','＞':'ダイナリ','<':'ショーナリ','≤':'イカ','≥':'イジョー','²':'の、にじょう','－':'ひく','〜':'から','～':'から','Σ':'シグマ','|':'','○':'マル','●':'クロマル','□':'シカク','✓':'','『':'「','』':'」','【':'「','】':'」','+':'たす','/':'、','(':'、',')':'、','[':'、',']':'、','…':'、','·':'、'}.items(): out=out.replace(a,b)
    return clean(out)
# 数式の直後にくる漢字の読み
AFTER=[(r'^型','ガタ'),(r'^上の点','ウエのテン'),(r'^上(?=[のにをで、])','ウエ'),(r'^本(?!当|数)','ホン'),(r'^個','コ'),(r'^人(?!数)','ニン'),(r'^回(?!転|り|す|し)','カイ'),(r'^通り','トオリ'),(r'^倍','バイ'),(r'^次(?!に|数)','ジ'),(r'^乗','ジョウ'),(r'^桁','ケタ'),(r'^円','エン'),(r'^枚','マイ'),(r'^辺','ヘン'),(r'^点(?=[をでの、がに])','テン'),(r'^番目','バンメ'),(r'^間(?=[、。でにの]|$)','カン'),(r'^軸','ジク'),(r'^方向','ホーコー'),(r'^座標','ザヒョー'),(r'^以上','イジョー'),(r'^以下','イカ'),(r'^未満','ミマン'),(r'^進法','シンホー'),(r'^進数','シンスー'),(r'^項','コー'),(r'^分(?=[、。間後で]|$)','フン'),(r'^組(?!立|み|合)','クミ'),(r'^君','クン'),(r'^日','ニチ'),(r'^種類','シュルイ')]
