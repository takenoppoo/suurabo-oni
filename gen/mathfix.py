# -*- coding: utf-8 -*-
"""数式の書きまちがい（生の <、\\sinx、$…$）を直す。サイト（integrate.py）とPDF（lib.py）の両方で使う"""
import re
SEG=re.compile(r'\\\(.+?\\\)|\\\[.+?\\\]',re.S)
# ---- 余分なカッコ・係数1・数式の中の日本語 ----
_B=r'\{(?:[^{}]|\{[^{}]*\})*\}'
_T=r'(?:\d+(?:\.\d+)?|\d*\s?[a-z]|\\d?frac(?:'+_B+r'|\d)(?:'+_B+r'|\d))'          # 数・文字1つ・分数
_O,_C=r'(?:\\left)?\(\s*',r'\s*(?:\\right)?\)'
_NUM=_O+r'-?\s*\d+'+_C                                                               # (3) や (-2)（数どうしの積を見分ける）
_END=r"(?!\s*(?:[\^_'\d]|"+_NUM+r'))'
_FR=_O+r'-?\s*\\d?frac'
_ONE=re.compile(r'\s*(?:[a-zA-Z(]|\\left\(|\\sqrt|\\sin|\\cos|\\log|\\vec)')
_TX=re.compile(r'(\\(?:text|mbox|mathrm|textbf)\{[^{}]*\})')
_J=r'[ぁ-んァ-ヶー一-龥々（）、。：・「」]'
_JA=re.compile(r'(?:'+_J+r'(?: ?\d+ ?(?='+_J+r'))?)+')
def _one(m):
    """カッコを外した中身。係数の 1 は書かない"""
    t=m.group(2)
    if 'frac' in t and re.match(r'\s*'+_FR,m.string[m.end():]): return m.group(0)      # (4/5)(5/13) のような分数どうしの積はそのまま
    return m.group(1)+('' if t=='1' and _ONE.match(m.string,m.end()) else t)
def _neg(m):
    a=_one(m); return a if a==m.group(0) else '-'+a[1:]
def _drop1(m):
    """=1(A) → =A（うしろに続きがないとき）、それ以外の 1(A) → (A)"""
    q=re.match(r'(?:\\left)?\(([^(),]*?)(?:\\right)?\)(?=\s*(?:=|\\\]|\\\)|\\ |$))',m.string[m.end():])
    return m.group(1)+('\x01' if q and m.group(1)[-1:] in '=[(' else '')
def unparen(t):
    """x-(3) → x-3、(2)S_n → 2S_n、1(n-1) → (n-1) など。負の数、累乗、f(2)、(1)(-2) のような積のカッコは残す"""
    t=re.sub(r'\\(sin|cos|tan|log)\{\\left\(\s*([a-z])\s*\\right\)\}',r'\\\1 \2',t)
    t=re.sub(r'(?<![a-zA-Z])([xyz])\s*-\s*'+_O+r'-\s*('+_T+r')'+_C+r'(?=\s*(?:[)|}]|\\right[)|]|\\ ))',r'\1+\2',t)      # (y-(-1)) → (y+1)
    Z=r'-\s*'+_O+'0'+_C
    t=re.sub(r'(?<![a-zA-Z])1?(?:\\left)?\(([a-z])\s*'+Z+_C,r'\1',t); t=re.sub(r'(?<![a-zA-Z])([a-z])\s*'+Z,r'\1',t)     # (x-(0)) → x
    t=re.sub(r'(?<![a-zA-Z}\'])(?:\\left)?\(([a-z])(?:\\right)?\)(?=\^)',r'\1',t)      # (x)^2 → x^2
    t=re.sub(r'((?<![a-zA-Z])[a-z](?:\^\{?\d\}?)?|\)\^2)\s*\+\s*'+_O+r'-\s*('+_T+')'+_C+r'(?=\})',r'\1-\2',t)      # t+(-2) → t-2（分子の終わり）
    t=re.sub(r'(?<=\)\^2)\+0(?=\})','',t)
    t=re.sub(r'(\\cdot|\\times)\s*'+_O+'('+_T+')'+_C+_END,lambda m:m.group(1)+(' ' if m.group(2)[0].isalpha() else '')+m.group(2),t)
    t=re.sub(r'(\+)\s*'+_O+r'-\s*('+_T+')'+_C+_END+r'(?=\s*(?:[a-zA-Z(]|\\left\())',_neg,t)      # +(-2)(y-1) → -2(y-1)
    t=re.sub(r'([+\-]\s*)'+_O+'('+_T+')'+_C+_END,_one,t)
    t=re.sub(r'((?:^\\[\[(]|=|\\\{|(?<!_)(?<!\^)\{|\||\()\s*)'+_O+'('+_T+')'+_C+_END+r'(?=\s*(?:[+\-=a-zA-Z(]|\\left|\\cdot|\\times))',_one,t)
    t=re.sub(r'(=\s*)'+_O+r'(-\s*'+_T+')'+_C+_END+r'(?=\s*(?:[a-zA-Z(]|\\left\())',_one,t)                        # =(-3/2)(x-3) → =-3/2(x-3)
    t=re.sub(r'([=+\-]|^\\[\[(]|\\\{)\s*1\s*(?=(?:\\left)?\()(?!'+_NUM+')',_drop1,t)                      # 1(n-1) → (n-1)
    t=re.sub(r'\x01(?:\\left)?\(([^(),]*?)(?:\\right)?\)',r'\1',t)
    t=re.sub(r'(?<==)([^=(),]{3,60})=([^=(),]{3,60})(?=\\\]|\\\))',lambda m:m.group(2) if re.sub(r'[\s{}]','',m.group(1))==re.sub(r'[\s{}]','',m.group(2)) else m.group(0),t)
    t=re.sub(r'(?<=[+\-])1(?=[a-z](?![a-z]))','',t)
    return re.sub(r'(?<=[^=\[({\s])\s*[+\-]\s*0\s*\([^()]*\)','',t)                                                  # +0(n-1) → なし
_RT=r'(?:\d+ )?\\sqrt\{\d+\}|\\dfrac\{(?:\d+ )?\\sqrt\{\d+\}\}\{\d+\}'
_NN=r'\d+|\\dfrac\{\d+\}\{\d+\}'
_VS=r'((?:^\\[\[(]|[=,<{(:\[;]|\\leqq|\\geqq|\\Rightarrow|\\left\(|\\pm|\\ |\})\s*)'
_VE=r'(?=\s*(?:$|[=,<)}&;]|\\[,\])]|\\ |\\leqq|\\geqq|\\quad|\\qquad|\\right|\\text))'
def order(t):
    """-4√5+9 → 9-4√5、4√5+9 → 9+4√5（ふつうの並び順）"""
    t=re.sub(_VS+r'- ('+_RT+r') \+ ('+_NN+'|'+_RT+')'+_VE,r'\1\3 - \2',t)
    return re.sub(_VS+'('+_RT+r') \+ ('+_NN+')'+_VE,r'\1\3 + \2',t)
def jatext(t):
    p=_TX.split(t)
    for i in range(0,len(p),2): p[i]=_JA.sub(lambda m:r'\text{'+m.group(0)+'}' if re.search('[ぁ-んァ-ヶ一-龥]',m.group(0)) else m.group(0),p[i])
    return ''.join(p)
def fixmath(h):
    h=h.replace('\x07lpha','\\alpha')
    """数式の中の生の < や、\\sinx のような書きまちがいを直す"""
    def f(m):
        t=re.sub(r'<','&lt;',m.group(0))
        t=re.sub(r'(\\cdot|\\times)\s*-\s*(\\d?frac\{(?:[^{}]|\{[^{}]*\})*\}\{(?:[^{}]|\{[^{}]*\})*\}|\\d?frac\d\d|\d+(?:\.\d+)?)(?![\d^])',r'\1{(-\2)}',t)   # 3\cdot-2 → 3\cdot(-2)。{ } は「音声では今までどおり、かけるマイナス2と読む」の目印
        F=r'\\d?frac\{(?:[^{}]|\{[^{}]*\})*\}\{(?:[^{}]|\{[^{}]*\})*\}'
        t=re.sub(r'\\(sin|cos|tan)(?:\\,)?\s*-\s*('+F+r')',r'\\\1\\left(-\2\\right)',t)                 # cos−π/4 → cos(−π/4)
        t=re.sub(r'\\(sin|cos|tan)\\theta\^(\{\d+\}|\d)',r'\\\1^\2\\theta',t)                    # cosθ² → cos²θ
        t=order(unparen(jatext(t)))
        t=re.sub(r'(?<!\^)(?<!\^\{)('+F+r')(?=\^)',r'\\left(\1\\right)',t)                       # 分数の累乗にカッコ
        t=re.sub(r'(?<![\d.^_{,(/\w}])1\s*(?=\\int|\\sum)|(?<=\\\\)1(?=[a-z](?![a-z]))','',t)       # 1∫ → ∫
        t=re.sub(r'(?<![a-zA-Z\\])([a-z](?:\^\{?\d\}?)?)[+\-]0(?![\d.a-z(])(?!\\(?![)\] ]|quad|qquad|leqq|geqq))',r'\1',t)  # x+0 → x
        t=re.sub(r'(?<==)([^=<>]{3,60})=\1(?=\\\]|\\\))',r'\1',t)                               # A=A → A
        t=re.sub(r'(?<=[+\-=\[{(])1 (?=[a-z](?![a-z]))','',t)   # 1 x → x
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
