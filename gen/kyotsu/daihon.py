# 台本（dN.txt の @v）を、動画の行に分ける
import re
from load import load
from part import PART
K={'エックス':'x','ワイ':'y','ゼット':'z','アルファ':'α','ベータ':'β','コサイン':'cos','サイン':'sin','タンジェント':'tan','パイ':'π','エフの0':'f(0)','エフ':'f','エイチ':'H','エスの1':'S(1)','エスのa':'S(a)','エス':'S','ジー':'g','ビー':'B','カンマ':', ','イコール':'＝'}
M='0-9a-zA-Zαβπωθ√²³)'
def cap(s):
    s=re.sub('《.*?》','',s)
    s=s.replace('プラスマイナス','±')
    for a,b in K.items(): s=s.replace(a,b)
    s=re.sub(r'マイナス(?=[0-9a-zA-Zπ])','−',s);s=re.sub(r'ルート(?=[0-9a-zA-Z])','√',s)
    for _ in range(2):
        for a,b in (('たす','＋'),('ひく','−'),('かける','×'),('わる','÷')): s=re.sub(rf'(?<=[{M}]){a}(?=[{M}])',b,s)
    return s
AZ=dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ','エー ビー シー ディー イー エフ ジー エイチ アイ ジェイ ケー エル エム エヌ オー ピー キュー アール エス ティー ユー ブイ ダブリュー エックス ワイ ゼット'.split()))
YO=[(r'(\d)分の',r'\1ブンの'),('四分位','シブンイ'),('四角形','シカクケイ'),('底面','テイメン'),('弓形','ユミガタ'),(r'底(?=[にがとをは])','テイ'),('外れ値','ハズレチ'),('いくつ分','いくつブン'),('枚数分','枚数ブン'),('いちばん上','いちばんウエ'),(r'負(?!け)','フ'),(r'(?<![一-龠0-9本])辺(?![一-龠])','ヘン'),(r'(?<![一-龠])値(?![一-龠])','アタイ'),('その間','そのアイダ'),(r'(?<![一-龠])球(?![一-龠])','キュウ'),(r'(?<![一-龠])正(?=[にのはで、])','セイ'),('高さわから','高さ、わから'),(r'角(?=[A-Z])','カク')]
def yomi(s):
    s=re.sub(r'([一-龠々]+|[A-Za-z0-9＋−√]+)《(.*?)》',r'\2',s)
    for a,b in YO: s=re.sub(a,b,s)
    return re.sub('[A-Za-z]',lambda m:AZ[m[0].upper()],s)
SP={'-':'mina','+':'momo'}
def script(p):
    """[{t:'h',..}|{t:'m',tex}|{t:'f',name}|{t:'s',who,cap,yomi}]"""
    o=[];n=0
    for l in p['v']:
        if l.startswith('> '): k=PART[p['id']][n];n+=1;o.append({'t':'h','x':(f'({k}) ' if k!='0' else '')+cap(l[2:])})
        elif l.startswith('$ '): o.append({'t':'m','x':l[2:]})
        elif l.startswith('FIG '): o.append({'t':'f','x':l[4:].strip()})
        elif l[:2] in('- ','+ '): o.append({'t':'s','w':SP[l[0]],'cap':cap(l[2:]),'y':yomi(l[2:])})
        else: raise SystemExit('?? '+l)
    if o[0]['t']=='s' and o[1]['t'] in 'mf': o[0],o[1]=o[1],o[0]   # 最初の画面から式や図を出す
    return o
if __name__=='__main__':
    n=0;c=0
    for p in load():
        S=[e for e in script(p) if e['t']=='s'];n+=len(S);k=sum(len(e['y']) for e in S);c+=k;print(p['id'],len(S),k,end=' | ')
    print();print(n,c)
    import sys
    if len(sys.argv)>1:
        for p in load():
            for e in script(p):
                if e['t']=='s' and re.search('[xyzfgSHαβπ√＋−×÷]|sin|cos|tan',e['cap']): print(p['id'],e['cap'])
