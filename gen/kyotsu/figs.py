# 図（SVG）。ページ用（白地）と動画用（黒地）を同じ座標から作る
import math
class G:
    def __init__(s,x0,y0,x1,y1,w,dark):
        s.k=w/(x1-x0);s.x0=x0;s.y1=y1;s.w=w;s.h=(y1-y0)*s.k;s.o=[]
        s.ink='#fff' if dark else '#222';s.sub='#8fa3d8' if dark else '#8a8f9c';s.red='#ff5c8a' if dark else '#c0283c';s.blue='#4fd0ff' if dark else '#1F5FBF';s.fill='rgba(79,208,255,.22)' if dark else 'rgba(31,95,191,.13)';s.yel='#ffd63f' if dark else '#c77700';s.bg='#0d1030' if dark else '#fff'
    def p(s,q): return ((q[0]-s.x0)*s.k,(s.y1-q[1])*s.k)
    def line(s,a,b,c=None,w=2.2,d=''):
        a,b=s.p(a),s.p(b);s.o.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{c or s.ink}" stroke-width="{w}" stroke-linecap="round"'+(f' stroke-dasharray="{d}"' if d else '')+'/>')
    def poly(s,P,c=None,w=2.2,f='none',close=True):
        t=' '.join('%.1f,%.1f'%s.p(q) for q in P);s.o.append(f'<poly{"gon" if close else "line"} points="{t}" fill="{f}" stroke="{c or s.ink}" stroke-width="{w}" stroke-linejoin="round"/>')
    def circ(s,o,r,c=None,w=2.2,f='none',d=''):
        x,y=s.p(o);s.o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r*s.k:.1f}" fill="{f}" stroke="{c or s.ink}" stroke-width="{w}"'+(f' stroke-dasharray="{d}"' if d else '')+'/>')
    def dot(s,q,c=None): x,y=s.p(q);s.o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{c or s.ink}"/>')
    def t(s,q,tx,dx=0,dy=0,c=None,sz=17,it=False):
        x,y=s.p(q);s.o.append(f'<text x="{x+dx:.1f}" y="{y+dy+sz*.35:.1f}" text-anchor="middle" font-size="{sz}" font-weight="700" fill="{c or s.ink}" stroke="{s.bg}" stroke-width="3" paint-order="stroke" font-family="KaTeX_Main,\'Times New Roman\',\'Noto Sans CJK JP\',\'Hiragino Sans\',sans-serif"'+(' font-style="italic"' if it else '')+f'>{tx}</text>')
    def arc(s,o,a,b,r,c=None,w=2):
        P=[(o[0]+r*math.cos(math.radians(a+(b-a)*i/24)),o[1]+r*math.sin(math.radians(a+(b-a)*i/24))) for i in range(25)];s.poly(P,c,w,close=False)
    def svg(s,alt): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s.w:.0f} {s.h:.0f}" width="{s.w:.0f}" height="{s.h:.0f}" role="img" aria-label="{alt}">'+''.join(s.o)+'</svg>'
def pt(a,b,k): return (a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k)
def ang(o,a): return math.degrees(math.atan2(a[1]-o[1],a[0]-o[0]))
def cross(a,b,c,d):
    x1,y1=a;x2,y2=b;x3,y3=c;x4,y4=d;D=(x1-x2)*(y3-y4)-(y1-y2)*(x3-x4);t=((x1-x3)*(y3-y4)-(y1-y3)*(x3-x4))/D;return pt(a,b,t)
def tou(dk):
    g=G(-10,-15,72,70,300,dk);A,B=(0,0),(60,8);P=(27,34);Q=(27,62)
    g.poly([(-10,12),(72,20),(72,27),(-10,19)],'none',0,'rgba(80,170,255,.30)');g.t((62,22),'川',c=g.sub,sz=14)
    g.poly([A,B,P],f=g.fill);g.line(P,Q,g.yel,4);g.line(A,Q,g.red,2,'6 5');g.line(B,Q,g.red,2,'6 5')
    for q,n,dx,dy in((A,'A',-10,10),(B,'B',12,10),(P,'P',14,4),(Q,'Q',13,-2)): g.dot(q);g.t(q,n,dx,dy)
    g.arc(A,ang(A,B),ang(A,P),9,g.blue);g.t(A,'75°',46,-9,g.blue,14);g.arc(B,ang(B,P),ang(B,A)%360,9,g.blue);g.t(B,'60°',-42,-3,g.blue,14);g.t(pt(A,B,.5),'60 m',4,15,sz=15)
    return g.svg('川の向こうの塔PQと、こちらの岸の2点A、B')
def doten(dk):
    g=G(-1.2,-1.2,9.4,7.2,300,dk);A,B,C,D=(0,0),(8,0),(8,6),(0,6);P=(2,0);Q=(8,4)
    g.poly([A,B,C,D]);g.poly([D,P,Q],g.red,2.4,g.fill)
    for q,n,dx,dy in((A,'A',-11,9),(B,'B',12,9),(C,'C',12,-8),(D,'D',-11,-8)): g.t(q,n,dx,dy)
    for q,n,dx,dy in((P,'P',0,16),(Q,'Q',15,0)): g.dot(q,g.red);g.t(q,n,dx,dy,g.red)
    g.t((4,0),'→ 毎秒1',38,16,g.sub,13);g.t((4,6),'8',0,-12,sz=15);g.t((0,3),'6',-12,0,sz=15)
    return g.svg('長方形ABCDの辺の上を動く2点P、Q')
def ceva(dk):
    A=(3.4,6);B=(0,0);C=(8,0);D=pt(A,B,1/3);E=pt(A,C,.6);P=cross(B,E,C,D);F=cross(A,P,B,C);g=G(-1,-1,9,7,300,dk)
    g.poly([A,B,C],f=g.fill);g.line(B,E,g.blue);g.line(C,D,g.blue);g.line(A,F,g.red)
    for q,n,dx,dy in((A,'A',0,-14),(B,'B',-11,8),(C,'C',11,8),(D,'D',-13,-3),(E,'E',13,-6),(F,'F',0,16),(P,'P',14,-9)): g.dot(q);g.t(q,n,dx,dy)
    for a,b,n,dx,dy in((A,D,'1',-11,-4),(D,B,'2',-11,-4),(A,E,'3',10,-8),(E,C,'2',10,-8)): g.t(pt(a,b,.5),n,dx,dy,g.yel,15)
    return g.svg('三角形ABCと、線分BE、CD、直線AP')
def naisetsu(dk):
    B,C=(0,0),(7,0);A=(5/7,math.sqrt(25-25/49));D=(33/14,-math.sqrt(9-(33/14)**2));cy=(A[0]**2+A[1]**2-7*A[0])/(2*A[1]);O=(3.5,cy);R=math.hypot(*O);g=G(-1.4,cy-R-.7,8.4,cy+R+.5,290,dk)
    g.circ(O,R,g.sub);g.poly([A,B,D,C],f=g.fill);g.line(B,C);g.line(A,D,g.red,2.2,'6 5')
    for q,n,dx,dy in((A,'A',-9,-11),(B,'B',-13,4),(C,'C',13,4),(D,'D',-3,16)): g.dot(q);g.t(q,n,dx,dy)
    for a,b,n,dx,dy in((A,B,'5',-10,-3),(A,C,'8',9,-9),(B,C,'7',14,-10),(B,D,'3',-4,12)): g.t(pt(a,b,.5),n,dx,dy,g.yel,15)
    return g.svg('円に内接する四角形ABDC')
def shoot(dk):
    g=G(-.7,-.8,6,5.1,300,dk);f=lambda x:-.25*x*x+1.5*x+2
    g.line((-.5,0),(5.9,0),g.sub);g.line((0,-.4),(0,4.9),g.sub);g.poly([(x/20,f(x/20)) for x in range(0,81)],g.red,3,close=False);g.line((3.65,4),(4.35,4),g.yel,5);g.line((4.35,4.6),(4.35,3.7),g.ink,3)
    g.line((4,0),(4,4),g.sub,1.4,'4 4');g.line((0,4),(4,4),g.sub,1.4,'4 4');g.line((1,0),(1,3),g.blue,5);g.t((1,1.4),'相手',21,0,g.blue,14);g.t((1,3),'3',12,6,g.blue,15)
    g.dot((0,2),g.red);g.dot((4,4),g.yel)
    g.t((0,2),'2',-13,0);g.t((4,0),'4',0,14);g.t((1,0),'1',0,14);g.t((0,0),'O',-12,12);g.t((0,4),'4',-13,0);g.t((5.8,0),'x',2,-13,it=True);g.t((0,4.8),'y',14,0,it=True);g.t((4,4),'リング',-30,18,g.yel,13)
    return g.svg('ボールの通り道の放物線とリング')
def gomentai(dk):
    O=(4.2,9);D=(0,1.6);E=(3.4,0);F=(8.6,2.1);A=pt(O,D,.5);B=pt(O,E,.72);C=pt(O,F,.32);g=G(-.9,-.9,9.6,9.7,290,dk)
    for a in(A,B,C): g.line(O,a,g.sub,1.8,'5 5')
    g.poly([A,B,C],g.red,2.6,g.fill);g.line(A,D);g.line(B,E);g.line(C,F);g.line(D,E);g.line(E,F);g.line(D,F,None,1.8,'5 5')
    for q,n,dx,dy in((O,'O',0,-13),(A,'A',-14,-3),(B,'B',-13,9),(C,'C',14,-3),(D,'D',-12,5),(E,'E',0,15),(F,'F',12,5)): g.dot(q);g.t(q,n,dx,dy)
    g.t(pt(O,A,.5),'6',-11,-4,g.yel,15);g.t(pt(A,D,.5),'6',-11,-4,g.yel,15);g.t(pt(O,B,.55),'8',-10,4,g.yel,15);g.t(pt(O,C,.5),'4',12,-4,g.yel,15)
    return g.svg('点Oで交わる3直線と五面体ABC-DEF')
def sessen(dk):
    r=2*math.sqrt(3);O=(2*r,0);c=lambda a,k:(k*math.cos(math.radians(a)),k*math.sin(math.radians(a)));A=c(30,6);B=c(-30,6);C=c(30,3);D=c(-30,4.8);d=(D[0]-C[0],D[1]-C[1]);L=math.hypot(*d);k=((O[0]-C[0])*d[0]+(O[1]-C[1])*d[1])/L/L;Q=pt(C,D,k);g=G(-1,-4.4,11,4.4,310,dk)
    g.circ(O,r,g.sub);g.poly([(0,0),C,D],'none',0,g.fill);g.line((0,0),c(30,8));g.line((0,0),c(-30,8));g.line(pt(C,D,-.12),pt(C,D,1.12),g.red);g.line(O,A,g.blue,1.8,'5 4');g.line(O,B,g.blue,1.8,'5 4')
    for q,n,dx,dy in(((0,0),'P',-10,0),(A,'A',-4,-14),(B,'B',-4,15),(C,'C',-6,-13),(D,'D',-6,14),(Q,'Q',13,-3),(O,'O',11,0)): g.dot(q);g.t(q,n,dx,dy)
    g.arc((0,0),-30,30,1.1,g.yel);g.t((1.1,0),'60°',19,0,g.yel,14)
    return g.svg('円の外の点Pから引いた接線PA、PBと、Qにおける接線CD')
def naishin(dk):
    B,C=(0,0),(14,0);A=(5,12);I=(6,4);D=(6.5,0);cy=(25+144-70)/24;O=(7,cy);R=math.hypot(*O);l=math.hypot(1.5,12);E=(D[0]+1.5/l*math.sqrt(65)/2,-12/l*math.sqrt(65)/2);F=(5/13*(I[0]*5/13+I[1]*12/13),12/13*(I[0]*5/13+I[1]*12/13));g=G(-2.2,cy-R-1.6,16.2,cy+R+1.2,280,dk)
    g.circ(O,R,g.sub);g.poly([A,B,C],f=g.fill);g.circ(I,4,g.blue);g.line(A,E,g.red);g.line(I,F,g.blue,1.8,'4 4')
    for q,n,dx,dy in((A,'A',-6,-13),(B,'B',-13,4),(C,'C',13,4),(D,'D',12,11),(E,'E',3,15),(I,'I',13,2),(F,'F',-12,-5)): g.dot(q);g.t(q,n,dx,dy)
    return g.svg('三角形ABCの内接円と外接円、直線AI')
def koushi(dk):
    n=4;g=G(-1.2,-1,9.4,5.2,300,dk);g.poly([(0,0),(8,0),(0,4)],g.blue,2.2,g.fill);g.line((-.8,0),(9.2,0),g.sub);g.line((0,-.7),(0,5),g.sub);g.line((-.6,1),(9,1),g.red,2,'6 5')
    for y in range(5):
        for x in range(9):
            if x+2*y<=8: g.dot((x,y),g.red if y==1 else g.yel)
    g.t((8,0),'2n',0,15,it=True);g.t((0,4),'n',-13,0,it=True);g.t((0,0),'O',-11,12);g.t((8.4,1),'y=k',4,-13,g.red,15,True);g.t((9.1,0),'x',2,12,it=True);g.t((0,5),'y',13,4,it=True)
    return g.svg('領域Dと格子点（nが4のとき）')
def ryoiki(dk):
    g=G(-6.3,-5.8,6.6,6,290,dk);P=[(4,3)]+[(5*math.cos(math.radians(a)),5*math.sin(math.radians(a))) for a in [36.87+90*i/40 for i in range(41)]]+[(-3,4),(1,0)]
    g.poly(P,'none',0,g.fill);g.line((-6.1,0),(6.3,0),g.sub);g.line((0,-5.6),(0,5.8),g.sub);g.circ((0,0),5);g.poly([(-4.4,5.4),(1,0),(5.6,4.6)],g.red,2.4,close=False)
    for q,n,dx,dy in(((4,3),'P',16,4),((-3,4),'Q',-15,2)): g.dot(q);g.t(q,n,dx,dy)
    g.t((1,0),'1',4,14);g.t((5,0),'5',11,13);g.t((0,0),'O',-10,12);g.t((6.2,0),'x',0,-12,it=True);g.t((0,5.7),'y',13,2,it=True);g.t((.6,2.6),'D',0,0,g.yel,20,True)
    return g.svg('円と折れ線で囲まれた領域D')
def jushin(dk):
    r=2*math.sqrt(3);T=[(r*math.cos(math.radians(a)),r*math.sin(math.radians(a))) for a in(90,210,330)];g=G(-4.1,-2.9,4.1,4.3,290,dk);P=(2*math.cos(math.radians(20)),2*math.sin(math.radians(20)))
    g.poly(T,f=g.fill);g.circ((0,0),2,g.red,2.4)
    for q in T: g.line(P,q,g.blue,1.8,'5 4')
    g.line((0,0),P,g.yel,2.6)
    for q,n,dx,dy in((T[0],'A',0,-13),(T[1],'B',-10,12),(T[2],'C',10,12),((0,0),'G',-11,4),(P,'P',14,-4)): g.dot(q);g.t(q,n,dx,dy)
    return g.svg('正三角形ABCと、重心Gを中心とする円の上の点P')
