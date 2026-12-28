# 答えを、原稿とは別の計算（しらみつぶし・数値計算・sympy）で確かめる
from load import *
from sympy import *
from itertools import product,combinations,permutations
from fractions import Fraction as F
import math,cmath,random
A={p['id']:p['ans'] for p in load()}
bad=0;done={}
def ck(i,**kw):
    global bad
    a=dict(A[i]);
    for k,v in kw.items():
        e=a.pop(k,None); v=str(v)
        if e!=v: bad+=1;print('NG',i,k,'原稿',e,'計算',v)
    done[i]=a
    if a: print('未確認',i,a)
def near(x,y,e=1e-9): 
    global bad
    if abs(x-y)>e: bad+=1;print('NEAR NG',x,y)
s=math.sqrt; pi_=math.pi
# 1A-01
x=s(11+6*s(2));near(x,3+s(2));b=x-int(x)
ck('1A-01',ア=3,イ=2,ウ=int(x),エ=round(1/b-s(2)),オ=round(b*b+1/b/b),カキ=round(b**4+b**-4),クケ=int(b**-4))
ap=60*math.sin(pi_/3)/math.sin(pi_/4);h=ap*math.tan(pi_/6);bp=s(ap**2+3600-2*ap*60*math.cos(math.radians(75)))
near(ap,30*s(6));near(h,30*s(2));near(bp,30*(s(3)+1));near(h/bp,(s(6)-s(2))/2)
ck('1A-02',アイ=45,ウエ=30,オ=6,カキ=30,ク=2,ケコ=30,サ=1,シ=2,スセ=int(math.degrees(math.atan(h/bp))))
def S(t):
    P=(t,0);Q=(8,2*t) if t<=3 else (14-2*t,6)
    return abs((P[0])*(Q[1]-6)-(Q[0])*(P[1]-6))/2
for t in [0,.5,1.7,3]: near(S(t),t*t-3*t+24)
for t in [3,4,5.5,7]: near(S(t),42-6*t)
N=70000;m=sum(S(7*(k+.5)/N)<=22 for k in range(N))*7/N;near(m,14/3,1e-3)
mn=min(S(3*k/3000) for k in range(3001));near(mn,87/4)
ck('1A-03',ア=7,イ=3,ウエ=24,オカ=87,キ=4,クケ=42,コ=6,サシ=14,ス=3)
d=[4]*2+[5]*4+[6]*8+[7]*4+[8]*2
def var(d): u=F(sum(d),len(d));return sum((v-u)**2 for v in d)/len(d)
def mean(d): return F(sum(d),len(d))
d2=d[1:]+[8];assert var(d2)<var(d);assert var(d)==F(12,10) and mean(d2)==F(62,10)
y=[2*v-6 for v in d];assert var(y)==4*var(d)
ck('1A-04',ア=mean(d),イ=1,ウ=2,エ=2,オ=mean(y),カ=2,キ='#2',ク=6,ケ=2,コ='#0')
r3=list(product(range(1,7),repeat=3));r4=list(product(range(1,7),repeat=4))
f1=F(sum(max(r)<=4 for r in r3),216);n4=sum(max(r)==4 for r in r3);n42=sum(max(r)==4 and min(r)==2 for r in r3);q=F(sum(max(r)==4 and min(r)==2 for r in r4),1296)
ck('1A-05',ア=f1.numerator,イウ=f1.denominator,エオ=n4,カキ=n42,クケ=q.numerator,コサシ=q.denominator)
L=[(25*a+5*b+c,b) for a in range(1,5) for b in range(5) for c in range(1,5) if 25*a+5*b+c==49*c+7*b+a]
assert len(L)==2
for a,b,c in product(range(5),repeat=3): assert (24*a-48*c-2*b)==2*(12*(a-2*c)-b)
x=next(x for x in range(1,99) if (51*x-1)%40==0)
ck('1A-06',アイ=12,ウ=2,エ=L[0][1],オカ=min(L)[0],キクケ=max(L)[0],コサ=x,シスセ=next(k for k in range(1,9999) if k%51==3 and k%40==1))
Av=Matrix([Rational(1),Rational(5)]);B=Matrix([0,0]);C=Matrix([Rational(7),0])
def inter(p,q,r,t):
    a,b=symbols('a b');so=solve(list(p+(q-p)*a-r-(t-r)*b),[a,b]);return p+(q-p)*so[a],so[a]
D_=Av+(B-Av)/3;E_=Av+(C-Av)*Rational(3,5);P,u=inter(B,E_,C,D_);_,v=inter(C,D_,B,E_);Fp,w=inter(B,C,Av,P)
assert w==Rational(3,4) and u==Rational(5,6) and v==Rational(1,2)
# AB=3k,AC=5l,3k^2=15l^2
near(3/s(5),3*s(5)/5)
ck('1A-07',ア=3,イ=1,ウ=5,エ=1,オ=1,カ=1,キ=3,ク=5,ケ=2,コ=5)  # CD=6*AC/AB=6*sqrt5/3
near(6*s(5)/3,2*s(5))
X,a,b=symbols('X a b');assert expand((a*X-b)*(X-2)-(a*X**2-(2*a+b)*X+2*b))==0
cnt=0
for k in range(-60,61):
    if k==0: continue
    if F(3,k).denominator==1 and F(3,k)!=2: cnt+=1
ck('1A-08',ア='#2',イ=2,ウ=3,エ='#1',オ=3,カ=2,キ=cnt)
Aang=math.degrees(math.acos((25+64-49)/80));near(Aang,60)
# 座標で四角形
import cmath
Rr=7/(2*math.sin(pi_/3));
Bc=complex(0,0);Cc=complex(7,0);Ac=complex((25+49-64)/14,s(25-((25+49-64)/14)**2))
near(abs(Ac-Cc),8)
Dc=complex((9+49-25)/14,-s(9-((9+49-25)/14)**2));near(abs(Dc-Cc),5);near(abs(Ac-Dc),7)
O=complex(3.5,(Ac.real**2+Ac.imag**2-7*Ac.real)/(2*Ac.imag));near(abs(O),abs(O-Dc));near(abs(O),abs(O-Ac))
area=.5*7*(Ac.imag-Dc.imag);near(area,55*s(3)/4);near(3.5*Ac.imag,10*s(3))
ck('1A-09',アイ=60,ウエ=10,オ=3,カ=3,キクケ=120,コ=5,サシ=55,ス=3,セ=4,ソ=7)
p=symbols('p',positive=True);qq=4*p+Rational(1,2)
assert simplify(-16*p+4*qq+2-4)==0
sol=[r for r in solve(2+qq**2/(4*p)-Rational(17,4),p) if r>Rational(1,8)];assert sol==[Rational(1,4)]
assert solve(qq/(2*p)-4,p)==[Rational(1,8)];assert solve(-p+qq+2-3,p)==[Rational(1,6)]
ck('1A-10',ア=4,イ=1,ウ=2,エ=8,オ=4,カ=(qq/(2*p)).subs(p,sol[0]),キ=6)
d=[8,10,12,14,15,16,18,20,22,24,40]
iq=d[8]-d[2];ol=[v for v in d if v<=d[2]-1.5*iq or v>=d[8]+1.5*iq]
ck('1A-11',アイ=iq,ウ=len(ol),エ=0,オ=5,カキ=9+16+12,クケ=25-12,コ=2,サ=1,シ='#0',ス='#1')
OE=F(72,8);OF_=F(72,4);v=F(6,12)*F(8)/OE*F(4)/OF_
ck('1A-12',アイ=72,ウ=OE-8,エオ=OF_-4,カ='#3',キ=2,ク=3,ケ=9,コ=v.numerator,サシ=v.denominator)
pr=list(permutations([1]*3+[0]*7,3)); # 重複込みで等確率
n=len(pr);w2=F(sum(r[0]+r[1]==2 for r in pr),n);w1=F(sum(r[0]+r[1]==1 for r in pr),n)
b1=F(sum(r[0] for r in pr),n);b2=F(sum(r[0]==0 and r[1]==1 for r in pr),n);b3=F(sum(r==(0,0,1) for r in pr),n)
EA=600*w2+150*w1;EB=300*b1+120*b2+40*b3
ck('1A-13',ア=w2.numerator,イウ=w2.denominator,エ=w1.numerator,オカ=w1.denominator,キクケ=EA,コ=b2.numerator,サシ=b2.denominator,ス=b3.numerator,セソ=b3.denominator,タチツ=EB,テ='#1' if EA<120<EB else '?',トナニ=next(z for z in range(0,999,10) if 600*w2+z*w1>=EB))
Dv=lambda n:{k for k in range(1,n+1) if n%k==0}
assert Dv(72)&Dv(108)==Dv(36);assert all((n%m==0)==(Dv(m)<=Dv(n)) for m in range(1,40) for n in range(1,40))
ck('1A-14',アイ=len(Dv(72)),ウエ=len(Dv(108)),オカ=max(Dv(72)&Dv(108)),キク=len(Dv(72)|Dv(108)),ケ='#2',コ=sum(Dv(m)&Dv(60)==Dv(12) for m in range(1,101)))
# 1A-15 座標
r=6/s(3);O=complex(s(36+r*r),0);
Cp=3*cmath.exp(1j*pi_/6);Dp=4.8*cmath.exp(-1j*pi_/6);near(abs(Cp-Dp),4.2)
dist=abs(((Dp-Cp).conjugate()*(O-Cp)).imag)/abs(Dp-Cp);near(dist,r);near(r,2*s(3));near(6*r,12*s(3));near(.5*3*4.8*s(3)/2,18*s(3)/5)
ck('1A-15',ア=2,イ=3,ウエ=12,オ=3,カキ=12,クケ=24,コ=5,サシ=21,ス=5,セソ=18,タ=3,チ=5)
f=lambda x:2*(x-3)**2-11
g=[f(k/1000) for k in range(4001)];assert max(g)==7 and min(g)==-11
ts=[t/100 for t in range(-500,900) if abs(max(f(t/100+j/100) for j in range(201))-7)<1e-9]
ck('1A-16',ア=3,イ=0,ウ=2,エオカ=-11,キク=-2,ケ=7,コ=2,サシ=12,ス=f(0),セ=int(ts[0]),ソ=int(ts[1]));assert len(ts)==2
xs=[1,2,3,4,5];ys=[2,4,3,5,6]
cov=lambda x,y:mean([a*b for a,b in zip(x,y)])-mean(x)*mean(y)
near(float(cov(xs,ys))/s(var(xs)*var(ys)),.9);X6=xs+[9];Y6=ys+[4];near(float(cov(X6,Y6))/s(var(X6)*var(Y6)),.45)
assert cov(xs,ys)==F(18,10)
ck('1A-17',ア=var(xs),イ=var(ys),ウ=1,エ=8,オ=0,カ=9,キ=mean(X6),ク=mean(Y6),ケ=0,コサ=45,シ='#2',ス='#1')
Bz=0j;Cz=14+0j;Az=complex((169+196-225)/28,12);near(abs(Az),13);near(abs(Az-Cz),15)
I=(14*Az+15*Bz+13*Cz)/42;Dz=complex(6.5,0);near(((Dz-Az).conjugate()*(I-Az)).imag,0);near(abs(Az-I),s(65));near(abs(Az-I),2*abs(I-Dz))
O=complex(7,(Az.real**2+Az.imag**2-14*Az.real)/(2*Az.imag));Ez=Dz+(Dz-Az)/abs(Dz-Az)*s(65)/2;near(abs(Ez-O),abs(O))
ck('1A-18',ア=round(I.imag),イウ=13,エ=2,オ=2,カ=1,キ=7,クケ=65,コサ=65,シ=2,ス=5,セソタ=84+21*5)
gm=list(combinations(range(4),2))
def lea(pA):
    t={}
    for o in product((0,1),repeat=6):
        w=[0]*4;pr=F(1)
        for (i,j),r in zip(gm,o):
            q=pA if i==0 else F(1,2);pr*=q if r else 1-q;w[i if r else j]+=1
        M=max(w);k=(w[0],tuple(i for i in range(4) if w[i]==M));t[k]=t.get(k,0)+pr
    return t
t=lea(F(1,2));z=lambda c:sum(v for k,v in t.items() if c(*k))
a3=z(lambda w,l:w==3);an=z(lambda w,l:len(l)==1);n3=z(lambda w,l:len(l)==3);n2=z(lambda w,l:len(l)==2)
t2=lea(F(2,3));z2=lambda c:sum(v for k,v in t2.items() if c(*k))
c1=z2(lambda w,l:w==2);c2=z2(lambda w,l:w==2 and 0 in l);c3=z2(lambda w,l:l==(0,))/z2(lambda w,l:0 in l)
ck('1A-19',ア=6,イ=1/a3,ウ=an.numerator,エ=an.denominator,オ=n3.numerator,カ=n3.denominator,キ=n2.numerator,ク=n2.denominator,ケ=c1.numerator,コ=c1.denominator,サ=c2.numerator,シ=c2.denominator,ス=c3.numerator,セソ=c3.denominator)
# 2B
LL=lambda x,y:math.log(y)/math.log(x)
c=sum(LL(3,y)+2*LL(y,3)<3-1e-12 for y in range(2,500))
for y in [k/1000 for k in range(1,5000) if k not in(1000,500,250)]:
    assert (LL(.5,y)+2*LL(y,.5)<3-1e-12)==((.25<y<.5) or y>1),y
ck('2B-01',ア=2,イ='#0',ウ=1,エ=2,オ=0,カ=c,キ='#2')
x=symbols('x');R=rem(x**10,(x-1)*(x-2),x);assert R==1023*x-1022 and rem(x**50,x**2+x+1,x)==-x-1 and rem(x**3,x**2+x+1,x)==1
ck('2B-02',ア=3,イ=2,ウエオカ=1023,キクケコ=1022,サ=1,シ='#3',スセ=sum(rem(x**k,x**2+x+1,x)==1 for k in range(10,100)))
t=symbols('t');Sx=integrate(3*(t-1)*(t-3),(t,0,x));assert expand(Sx)==x**3-6*x**2+9*x
ck('2B-03',ア=6,イ=9,ウ=1,エ=Sx.subs(x,1),オ=3,カ=Sx.subs(x,3),キ='#1',ク=-integrate(3*(t-1)*(t-3),(t,1,3)),ケ=max(solve(Sx-4,x)),コ=0,サ=4)
E=sum(F(1,5)**sum(o)*F(4,5)**(6-sum(o))*sum(o[i]*o[i+1] for i in range(5)) for o in product((0,1),repeat=6))
near(1.96*s(.2*.8/100),.0784)
ck('2B-04',アイ=20,ウ=4,エオ='07',カ='#2',キ='#1',ク=E.numerator,ケ=E.denominator)
a=3
for n in range(1,9): assert a==3**(n-1)+2; a=3*a-4
c=3
for _ in range(3): c=c*c-2*c+2
so=sorted(solve(x**2-2*x+2-2,x));c3=[r for r in solve((x**2-2*x+2)**2-2*(x**2-2*x+2)+2-2,x) if r.is_real];assert set(c3)==set(so)
ck('2B-05',ア=2,イ='#0',ウ=2,エ=1,オカキ=c,ク=so[0],ケ=so[1],コ='#1',サ='#2')
S_,T_=symbols('S_ T_');PQ=Matrix([-2+T_-1-S_,T_,3-S_]);sl=solve([diff(PQ.dot(PQ),S_),diff(PQ.dot(PQ),T_)],[S_,T_]);m=PQ.subs(sl)
assert m.dot(m)==12
ck('2B-06',ア=1,イウ=60,エ=3,オ=3,カ=sl[S_],キ=sl[T_],ク=2,ケ=3,コサ=m.dot(m)+2)
def roots(f,a,b,N=200003):
    r=[];h=(b-a)/N;v=[abs(f(a+h*i)) for i in range(N+1)]
    for i in range(N+1):
        if v[i]<1e-4 and (i==0 or v[i]<=v[i-1]) and (i==N or v[i]<v[i+1]): r.append((a+h*i)/pi_)
    return r
r1=roots(lambda x:math.cos(2*x)-math.sin(x),0,2*pi_);r2=roots(lambda x:math.cos(3*x)-math.sin(x),0,pi_)
assert [round(v*24)for v in r1]==[4,20,36],r1
assert [round(v*24)for v in r2]==[3,15,18],r2
ck('2B-07',ア=2,イ=1,ウ=2,エオ=-1,カ=6,キ=5,ク='#2',ケ=8,コ=5,サ=3)
n=next(n for n in range(99) if .8**n<.1);B1=.1**.2
ck('2B-08',ア=3,イウエオ='0970',カキ=n,クケ=round(B1*100),コ=next(m for m in range(99) if .8**4*B1**m<.01-1e-15),サシ=len(str(2**100)),ス=str(2**100)[0])
f=3*x**2-6*x;g=-3*x**2+12*x-12;H=integrate(f-g,x);assert expand(H)==2*x**3-9*x**2+12*x
Cs=sorted(-H.subs(x,v) for v in (1,2))
for C in Cs: assert len(set(solve(H+C,x)))==2
assert discriminant(H+symbols('C'),x)!=0
ck('2B-09',ア=0,イ=2,ウ='#3',エ=6,オ=2,カ=9,キク=12,ケ=sum(r.is_real for r in solve(H,x)),コサ=Cs[0],シス=Cs[1],セ=integrate(g-f,(x,1,2)))
Dn=lambda n:sum(1 for x in range(2*n+1) for y in range(n+1) if x+2*y<=2*n)
En=lambda n:sum(1 for x in range(n+1) for y in range(n*n+1) if x*x<=y<=n*x)
for n in range(1,9): assert Dn(n)==(n+1)**2 and En(n)*6==(n+1)*(n*n-n+6)
ck('2B-10',ア=2,イ=2,ウ=1,エ=1,オカ=next(n for n in range(1,99) if Dn(n)>=1000),キ='#1',ク=6,ケ=6,コサシ=En(10))
ck('2B-11',アイウエ='0668',オカ=round(66.8),キ=1,クケコ=300,サシス=303,セソタ=400,チ=2,ツ=0,テ='#0')
Aa=Matrix([3,0,0]);Bb=Matrix([Rational(3,2),3*sqrt(3)/2,0]);Cc=Matrix([Rational(3,2),sqrt(3)/2,sqrt(6)])
for u,v in ((Aa,Bb),(Bb,Cc),(Cc,Aa)): assert simplify(u.dot(v)-Rational(9,2))==0 and simplify(v.dot(v)-9)==0
G=(Aa+Bb+Cc)/3;V=abs(Matrix.hstack(Aa,Bb,Cc).det())/6;assert simplify(V-9*sqrt(2)/4)==0 and simplify(G.dot(G))==6
ck('2B-12',ア=9,イ=2,ウ=6,エ=9,オ=2,カ=4,キ=3,ク=2,ケ=6,コ=3,サ=2,シ=3,ス=3)
al=1+sqrt(3)*I_ if False else 1+sqrt(3)*sympify('I');assert expand(al**6)==64 and expand(al**3)==-8
z=3+s(3)*1j;near(((z-4)/z).real,0);near(cmath.phase(z),pi_/6);near(abs(z-2),2);near(abs(z),2*s(3))
ck('2B-13',ア=2,イ=3,ウエ=64,オ=3,カ='#2',キ=2,ク=2,ケ=2,コ=3,サ=3,シ=3)
n=1201;pts=[(i*10/(n-1)-5,j*10/(n-1)-5) for i in range(n) for j in range(n)];pts=[q for q in pts if q[0]**2+q[1]**2<=25+1e-9 and q[1]>=abs(q[0]-1)-1e-9]
near(max(a+2*b for a,b in pts),5*s(5),.03);near(max(2*a+b for a,b in pts),11,.02);near(min(2*a+b for a,b in pts),-2,.02);near(len(pts)*(10/(n-1))**2,(25*pi_-2)/4,.05)
ck('2B-14',ア=4,イ=3,ウエ=-3,オ=4,カ=5,キ=5,クケ=11,コサ=-2,シス=90,セソ=25,タ=2)
for A1 in [.2,.7,1.3,2]:
    B1=2*pi_/3-A1;near(math.sin(A1)+math.sin(B1),s(3)*math.cos((A1-B1)/2));near(math.sin(A1)+math.sin(B1),s(3)*math.sin(A1+pi_/6));near(math.sin(A1)*math.sin(B1),.5*math.cos(A1-B1)+.25)
ck('2B-15',ア='#1',イ=3,ウ=2,エ=3,オ=6,カ=2,キ=6,ク=1,ケ=4,コ=3,サ=4)
t=symbols('t',positive=True);c=x**3-3*x;l=(3*t**2-3)*x-2*t**3
assert expand(c-l-(x-t)**2*(x+2*t))==0 and simplify(integrate(c-l,(x,-2*t,t))-Rational(27,4)*t**4)==0
def nr(k): return len({r for r in Poly(-2*x**3+3*x**2-3-k,x).real_roots()})
assert [nr(Rational(k,10)) for k in(-31,-30,-29,-21,-20,-19)]==[1,2,3,3,2,1]
ck('2B-16',ア=3,イ=3,ウ=2,エ='#3',オカ=27,キ=4,ク=2,ケ=3,コ=3,サシ=-3,スセ=-2)
for n in range(1,9):
    assert sum(k*2**k for k in range(1,n+1))==(n-1)*2**(n+1)+2
    assert sum(F(1,k*(k+1)*(k+2)) for k in range(1,n+1))==F(1,4)-F(1,2*(n+1)*(n+2))
ck('2B-17',ア='#1',イ=1,ウエ=-2,オ=1,カ=2,キクケコサ=sum(k*2**k for k in range(1,11)),シ=2,ス=4,セ=4,ソタチツ=sum(k*(k+1)*(k+2) for k in range(1,9)))
ck('2B-18',ア='#0',イ='#1',ウエオ=320,カ=8,キ=2,ク=0,ケ='#0',コ='#1',サシス=next(n for n in range(320,400) if (n-320)/8>=1.64))
g=[2*s(3)*cmath.exp(1j*(pi_/2+2*pi_*k/3)) for k in range(3)];near(abs(g[0]-g[1]),6);best=0
for k in range(3600):
    p=2*cmath.exp(2j*pi_*k/3600);v=[q-p for q in g];near(sum(abs(q)**2 for q in v),48)
    ip=sum((v[i].conjugate()*v[(i+1)%3]).real for i in range(3));near(ip,-6);best=max(best,abs(v[0]))
near(best,2+2*s(3),1e-5)
ck('2B-19',ア=2,イ=3,ウ=3,エオ=36,カ=2,キ=2,ク=2,ケ=3,コ='#3')
z=1+s(3)*1j;near(abs(z+4/z-2),0);near(abs(z**3+8),0)
for k in range(20):
    th=k*.3;e=cmath.exp(1j*th);near(abs(2*e+2/e-4*math.cos(th)),0);w=4*e+1/e;near(w.real,5*math.cos(th));near(w.imag,3*math.sin(th))
ck('2B-20',ア=3,イ=2,ウエ=-8,オ=4,カ='#1',キ=5,ク=3,ケコ=25,サ=9,シ=4)
print('問題',len(done),'/',len(A),'NG',bad)
# 桁数とマスの数、選択肢の番号のかたより
from collections import Counter
import re
c=Counter();run=[]
for p in load():
    T='\n'.join(p['q']);bx=set(re.findall(r'\[\[(.+?)\]\]',T))
    if bx!=set(p['ans']): print('マスのちがい',p['id'],bx^set(p['ans']))
    for k,v in p['ans'].items():
        if v[0]=='#':
            c[v]+=1;run.append(v)
            if len(k)!=1: print('?',p['id'],k)
        elif len(v)!=len(k): print('桁',p['id'],k,v)
        if v[0]=='#' and not re.search(r'\{\{[^|}]*'+k+r'[^|}]*\|',T): print('選択肢なし',p['id'],k)
print(c,run)
