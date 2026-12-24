import math,random,subprocess
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
INK,PEACH,BLUE='#4A4543','#F9DCC7','#259CE6'; NAVY='#1F3A52'
L=[(256,58),(163,42,48),(113,110,45),(52,196,70),(50,278,53),(72,380,56),(125,450,58),(256,436,66)]
def body():
    d='M256 58'
    for x,y,r in L[1:]: d+=f'A{r} {r} 0 0 0 {x} {y}'
    pts=L[:]
    for i in range(len(pts)-1,0,-1):
        r=pts[i][2]; x,y=pts[i-1][:2]; d+=f'A{r} {r} 0 0 0 {512-x} {y}'
    return d+'Z'
B=body()
SUL='M168 87C188 86 203 95 213 110M344 87C324 86 309 95 299 110M135 402C163 402 182 416 188 443M170 412C180 403 192 400 207 401M377 402C349 402 330 416 324 443M342 412C332 403 320 400 305 401'
CODE='M206 212L160 256L206 300M272 194L240 318M306 212L352 256L306 300'
PX,PY,PW,PH,PR=118,162,276,190,50
A=math.radians(-31); u=(math.cos(A),math.sin(A)); n=(-u[1],u[0])
def sliver(cx,cy,l,w,flip):
    s=-1 if flip else 1
    a=(cx-s*u[0]*l/2,cy-s*u[1]*l/2); b=(cx+s*u[0]*l/2,cy+s*u[1]*l/2)
    q=lambda p,k:(p[0]+n[0]*k,p[1]+n[1]*k); f=lambda p:f'{p[0]:.1f} {p[1]:.1f}'
    m=((a[0]+b[0])/2,(a[1]+b[1])/2)
    return f'M{f(q(a,w/2))}Q{f(q(m,w/2))} {f(b)}Q{f(q(m,-w/2))} {f(q(a,-w/2))}Z'
def hatch(cx,cy,half,step,lo,hi,w,seed,reach):
    # tapered strokes entering alternately from each edge, as in the pencil original
    r=random.Random(seed);o='';i=0;k=-half
    while k<=half:
        l=r.uniform(lo,hi); s=1 if i%2 else -1
        half_ch=reach(k)
        px=cx+n[0]*k+s*u[0]*(half_ch-l/2); py=cy+n[1]*k+s*u[1]*(half_ch-l/2)
        o+=sliver(px,py,l,w*r.uniform(.8,1.15),s>0); k+=step; i+=1
    return o
circ=lambda R:(lambda k:math.sqrt(max(R*R-k*k,400))+34)
def rr(k):
    # chord half-length of panel along hatch direction
    best=0
    for t in range(0,200):
        x=n[0]*k+u[0]*t;y=n[1]*k+u[1]*t
        if abs(x)<PW/2 and abs(y)<PH/2: best=t
    return best+4
HB=hatch(256,258,225,19,120,250,8.5,5,circ(238))
def panel_hatch():
    # strokes start outside the panel edge and stop short of the code glyph
    r=random.Random(11);o=''
    def ray(x,y,s):
        t=0
        while PX<=x<=PX+PW and PY<=y<=PY+PH: x+=s*u[0];y+=s*u[1];t+=1
        return x,y,t
    cx,cy=PX+PW/2,PY+PH/2
    for k,s,l in[(-116,1,60),(-98,-1,96),(-80,1,84),(-62,-1,64),(-44,1,40),(-24,-1,34),(-4,-1,30),(12,1,30),(30,1,36),(48,-1,40),(64,1,66),(82,-1,84),(100,1,96),(118,-1,60)]:
        x0,y0=cx+n[0]*k,cy+n[1]*k
        # find a point of this hatch line inside the panel
        for t in sorted(range(-170,171),key=abs):
            x,y=x0+u[0]*t,y0+u[1]*t
            if PX<x<PX+PW and PY<y<PY+PH: break
        else: continue
        ex,ey,_=ray(x,y,s); L=l+12
        o+=sliver(ex+s*u[0]*12-s*u[0]*L/2,ey+s*u[1]*12-s*u[1]*L/2,L,6.5*r.uniform(.85,1.15),s>0)
    return o
HP=panel_hatch()
panel=lambda a:f'<rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" rx="{PR}" {a}/>'
st=lambda d,c,w:f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def mark(kind,p='m'):
    defs=f'<defs><clipPath id="{p}b"><path d="{B}"/></clipPath><clipPath id="{p}p">{panel("")}</clipPath></defs>'
    H=lambda c,o=1:f'<path clip-path="url(#{p}b)" d="{HB}" fill="{c}" fill-opacity="{o}"/>'
    P=lambda c,o=1:f'<path clip-path="url(#{p}p)" d="{HP}" fill="{c}" fill-opacity="{o}"/>'
    fill=lambda c:f'<path d="{B}" fill="{c}"/>'
    if kind=='sketch':
        return defs+fill(PEACH)+H('#fff')+st(B,INK,10)+st(SUL,INK,9)+panel(f'fill="{BLUE}"')+P('#8FD0F7')+panel(f'fill="none" stroke="{INK}" stroke-width="10"')+st(CODE,'#fff',14)
    if kind=='dark':
        return defs+fill(PEACH)+H('#fff')+st(SUL,INK,9)+panel(f'fill="{BLUE}"')+P('#8FD0F7')+panel(f'fill="none" stroke="{INK}" stroke-width="10"')+st(CODE,'#fff',14)
    if kind=='flat':
        return defs+fill(PEACH)+H('#fff',.85)+st(SUL,INK,11)+panel(f'fill="{BLUE}"')+st(CODE,'#fff',16)
    if kind=='line':
        return defs+fill('#fff')+st(B,BLUE,12)+st(SUL,BLUE,11)+panel(f'fill="{BLUE}"')+P('#fff',.9)+st(CODE,'#fff',22).replace('#fff',BLUE)+st(CODE,'#fff',15)
    if kind=='icon':
        return '<g transform="translate(10.2 9.2) scale(.96)">'+fill(PEACH)+st(B,INK,18)+f'<rect x="96" y="146" width="320" height="222" rx="58" fill="{BLUE}" stroke="{INK}" stroke-width="18"/>'+st('M200 206L148 257L200 308M280 192L232 322M312 206L364 257L312 308','#fff',26)+'</g>'
    if kind in('mono','white'):
        c=INK if kind=='mono' else '#fff'
        return f'<defs><mask id="{p}k" maskUnits="userSpaceOnUse" x="0" y="0" width="512" height="512"><rect width="512" height="512" fill="#fff"/>{st(CODE,"#000",16)}</mask></defs>'+st(B,c,12)+st(SUL,c,11)+panel(f'fill="{c}" mask="url(#{p}k)"')
def text(s,x,y,size,color,w=600,track=0):
    f=TTFont(f'barlow/package/files/barlow-latin-{w}-normal.woff2');g=f.getGlyphSet();c=f.getBestCmap();k=size/f['head'].unitsPerEm;o=''
    for ch in s:
        p=SVGPathPen(g,ntos=lambda v:f'{v:.2f}'.rstrip('0').rstrip('.'));gl=g[c[ord(ch)]];gl.draw(TransformPen(p,(k,0,0,-k,x,y)));o+=p.getCommands();x+=gl.width*k+track
    return f'<path d="{o}" fill="{color}"/>',x
def wrap(i,w=512,h=512,t='Rokita Lab'): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img"><title>{t}</title>{i}</svg>'
def lock(kind,c1,c2):
    a,x=text('Rokita',560,342,250,c1,600); b,x=text('Lab',x+52,342,250,c2,500)
    return wrap(mark(kind)+a+b,round(x+12),512)
out={f'rokita-lab-{n}':wrap(mark(k)) for n,k in dict(mark='sketch',mark_dark='dark',flat='flat',line='line',icon='icon',mono='mono',white='white').items()}
out['rokita-lab-horizontal']=lock('sketch',INK,BLUE); out['rokita-lab-horizontal_dark']=lock('dark','#FFFFFF','#7DD3FC')
if __name__=='__main__':
    for k,v in out.items(): open(f'out/{k}.svg','w').write(v)
