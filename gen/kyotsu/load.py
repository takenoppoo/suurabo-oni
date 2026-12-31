import re,glob,os
D=os.path.dirname(os.path.abspath(__file__))
KEY='[ア-ンー]+'
def load():
    P=[]
    for f in ['d1.txt','d2.txt','d3.txt','d4.txt']:
        p=None;sec=None
        for l in open(os.path.join(D,f),encoding='utf-8').read().split('\n'):
            m=re.match(r'@(\w+) ?(.*)$',l)
            if m:
                k,v=m.groups()
                if k=='id': p={'id':v,'q':[],'v':[]};P.append(p);sec=None;continue
                if k in('q','v'): sec=k;continue
                p[k]=v;sec=None;continue
            if sec and l.strip(): p[sec].append(l)
    for p in P:
        p['ans']=dict(x.split('=',1) for x in p['a'].split())
    return P
