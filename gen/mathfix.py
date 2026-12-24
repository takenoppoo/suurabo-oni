# -*- coding: utf-8 -*-
"""数式の書きまちがい（生の <、\\sinx、$…$）を直す。サイト（integrate.py）とPDF（lib.py）の両方で使う"""
import re
SEG=re.compile(r'\\\(.+?\\\)|\\\[.+?\\\]',re.S)
def fixmath(h):
    h=h.replace('\x07lpha','\\alpha')
    """数式の中の生の < や、\\sinx のような書きまちがいを直す"""
    def f(m):
        t=re.sub(r'<','&lt;',m.group(0))
        t=re.sub(r'\\leqq([a-z])',r'\\leqq \1',t); return re.sub(r'\\(sin|cos|tan)([xutaθ])(?![a-z])',r'\\\1 \2',t)
    return SEG.sub(f,dollar(h))
UNI=[(r'\\to',' → '),(r'\\infty','∞'),(r'\^2','²'),(r'\^3','³'),(r'\^n','ⁿ'),(r'\\[a-zA-Z]+\s*',''),(r'[{}$]','')]
def dollar(h):
    """$…$ と書かれて、そのまま表示されていた数式を直す"""
    if not re.search(r'\$[^$<>\n]{1,60}\$',h): return h
    def plain(m):
        t=m.group(0)
        for a,b in UNI: t=re.sub(a,b,t)
        return re.sub(r' +',' ',t)
    h=re.sub(r'<title>.*?</title>|<meta name="description"[^>]*>',lambda m:re.sub(r'\$[^$\n]{1,60}\$',plain,m.group(0)),h)
    p='<main' if '<main' in h else '<body'; q='</main>' if '<main' in h else '<script'   # PDF用のページには <main> がない
    a,s,b=h.partition(p); b,s2,c=b.partition(q)
    b=re.sub(r'(\\text\{[^{}]*\})\$([^$<>\n]{1,60})\$([^\\<]*)\\\]',r'\1\2\\text{\3}\\]',b)
    return a+s+re.sub(r'\$([^$<>\n]{1,60})\$',r'\\(\1\\)',b)+s2+c
