from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, random, os
from pathlib import Path

OUT = Path(r"C:\Users\zzg\Desktop\DEIM\forklift-pallet-localization\assets\images")
OUT.mkdir(parents=True, exist_ok=True)

SCALE = 2

def font(size, bold=False):
    candidates = []
    if bold:
        candidates += [r"C:\Windows\Fonts\seguisb.ttf", r"C:\Windows\Fonts\arialbd.ttf"]
    candidates += [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"]
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size*SCALE)
    return ImageFont.load_default()

def new_canvas(w,h,bg):
    return Image.new('RGB',(w*SCALE,h*SCALE),bg)

def D(im): return ImageDraw.Draw(im)

def sc_poly(poly): return [(int(x*SCALE), int(y*SCALE)) for x,y in poly]

def sc_box(box): return tuple(int(v*SCALE) for v in box)

def line(draw, xy, fill, width=1, joint=None):
    draw.line([tuple(int(v*SCALE) for v in p) for p in xy], fill=fill, width=width*SCALE, joint=joint)

def rect(draw, box, fill=None, outline=None, width=1, radius=0):
    box=sc_box(box)
    if radius:
        draw.rounded_rectangle(box, radius=radius*SCALE, fill=fill, outline=outline, width=width*SCALE)
    else:
        draw.rectangle(box, fill=fill, outline=outline, width=width*SCALE)

def ellipse(draw, box, fill=None, outline=None, width=1):
    draw.ellipse(sc_box(box), fill=fill, outline=outline, width=width*SCALE)

def polygon(draw, pts, fill=None, outline=None):
    draw.polygon(sc_poly(pts), fill=fill, outline=outline)

def text(draw, xy, s, fill, size=20, bold=False, anchor=None):
    draw.text((xy[0]*SCALE, xy[1]*SCALE), s, fill=fill, font=font(size,bold), anchor=anchor)

def add_noise(im, strength=6, seed=0):
    random.seed(seed)
    px = im.load()
    w,h=im.size
    for y in range(0,h,2):
        for x in range(0,w,2):
            n=random.randint(-strength,strength)
            r,g,b=px[x,y]
            val=(max(0,min(255,r+n)),max(0,min(255,g+n)),max(0,min(255,b+n)))
            px[x,y]=val
            if x+1<w: px[x+1,y]=val
            if y+1<h: px[x,y+1]=val
            if x+1<w and y+1<h: px[x+1,y+1]=val
    return im

def grid_floor(draw, w, h, color=(36,55,80), horizon=180):
    # warehouse perspective grid
    for x in range(-w, w*2, 90):
        line(draw, [(x,h),(w/2+(x-w/2)*0.12,horizon)], color, 1)
    for i in range(14):
        y = horizon + (h-horizon)*(i/14)**1.65
        line(draw, [(0,y),(w,y)], color, 1)

def draw_rack(draw, x, y, w, h, depth=35):
    c1=(58,78,105); c2=(244,178,57); pallet=(145,98,50)
    rect(draw,(x,y,x+w,y+h),fill=(26,38,55),outline=c1,width=2)
    for col in range(4):
        xx=x+col*w/3
        line(draw,[(xx,y),(xx,y+h)],c1,2)
    for row in range(4):
        yy=y+row*h/3
        line(draw,[(x,yy),(x+w,yy)],c2 if row else c1,2)
    for row in range(3):
        for col in range(3):
            px=x+18+col*w/3; py=y+18+row*h/3
            rect(draw,(px,py,px+42,py+20),fill=pallet,outline=(190,132,69),width=1)

def pallet_iso(draw, cx, cy, scale=1.0, color=(166,112,58), outline=(226,171,91)):
    # isometric pallet top and slats
    w=210*scale; d=95*scale; h=28*scale
    top=[(cx-w/2,cy),(cx,cy-d/2),(cx+w/2,cy),(cx,cy+d/2)]
    side1=[top[0],top[3],(top[3][0],top[3][1]+h),(top[0][0],top[0][1]+h)]
    side2=[top[3],top[2],(top[2][0],top[2][1]+h),(top[3][0],top[3][1]+h)]
    polygon(draw,side1,fill=(112,74,42),outline=outline)
    polygon(draw,side2,fill=(132,84,46),outline=outline)
    polygon(draw,top,fill=color,outline=outline)
    # slats
    for t in [-0.32,0,0.32]:
        p1=(cx-w/2 + w*(t+0.5), cy - d*(t+0.5)/2)
        p2=(p1[0]+42*scale, p1[1]+21*scale)
        line(draw,[(p1[0],p1[1]),(p2[0],p2[1])],(236,185,104),3)
    # fork openings
    for off in [-0.22,0.22]:
        rect(draw,(cx-35*scale+off*w,cy+22*scale,cx+10*scale+off*w,cy+36*scale),fill=(45,35,29),outline=None)

def forklift_side(draw, x, y, scale=1.0, body=(246,168,38)):
    # x,y bottom-left-ish
    # shadow
    ellipse(draw,(x+15*scale,y-25*scale,x+345*scale,y+22*scale),fill=(0,0,0,40) if False else (19,29,42))
    # wheels
    for wx,wr in [(x+65*scale,31*scale),(x+245*scale,38*scale)]:
        ellipse(draw,(wx-wr,y-wr,wx+wr,y+wr),fill=(13,20,30),outline=(80,95,112),width=3)
        ellipse(draw,(wx-wr*0.45,y-wr*0.45,wx+wr*0.45,y+wr*0.45),fill=(70,82,95),outline=(160,174,186),width=2)
    # chassis and counterweight
    rect(draw,(x+35*scale,y-95*scale,x+270*scale,y-35*scale),fill=body,outline=(255,213,92),width=2,radius=12)
    polygon(draw,[(x+35*scale,y-95*scale),(x+95*scale,y-160*scale),(x+185*scale,y-160*scale),(x+220*scale,y-95*scale)],fill=(239,151,35),outline=(255,213,92))
    # cabin glass
    polygon(draw,[(x+105*scale,y-150*scale),(x+181*scale,y-150*scale),(x+206*scale,y-98*scale),(x+88*scale,y-98*scale)],fill=(78,164,198),outline=(173,219,234))
    # mast
    rect(draw,(x+292*scale,y-205*scale,x+306*scale,y-28*scale),fill=(42,49,59),outline=(119,133,151),width=2)
    rect(draw,(x+318*scale,y-205*scale,x+332*scale,y-28*scale),fill=(42,49,59),outline=(119,133,151),width=2)
    line(draw,[(x+299*scale,y-198*scale),(x+326*scale,y-40*scale)],(99,115,132),2)
    # forks
    rect(draw,(x+308*scale,y-40*scale,x+500*scale,y-29*scale),fill=(74,86,98),outline=(175,187,199),width=1,radius=3)
    rect(draw,(x+308*scale,y-18*scale,x+500*scale,y-8*scale),fill=(74,86,98),outline=(175,187,199),width=1,radius=3)
    # light
    ellipse(draw,(x+260*scale,y-120*scale,x+285*scale,y-102*scale),fill=(255,236,128),outline=(255,249,186),width=1)

def draw_bbox(draw, box, color=(49,220,167), label=None):
    x1,y1,x2,y2=box
    # corners
    L=28
    segments=[((x1,y1),(x1+L,y1)),((x1,y1),(x1,y1+L)),((x2,y1),(x2-L,y1)),((x2,y1),(x2,y1+L)),((x1,y2),(x1+L,y2)),((x1,y2),(x1,y2-L)),((x2,y2),(x2-L,y2)),((x2,y2),(x2,y2-L))]
    for a,b in segments: line(draw,[a,b],color,4)
    if label:
        rect(draw,(x1,y1-34,x1+len(label)*12+18,y1-5),fill=(6,24,37),outline=color,width=1,radius=6)
        text(draw,(x1+9,y1-31),label,color,18,bold=True)

def arrow(draw, start, end, color, width=3):
    line(draw,[start,end],color,width)
    ang=math.atan2(end[1]-start[1], end[0]-start[0])
    l=16
    pts=[end,(end[0]-l*math.cos(ang-0.45),end[1]-l*math.sin(ang-0.45)),(end[0]-l*math.cos(ang+0.45),end[1]-l*math.sin(ang+0.45))]
    polygon(draw,pts,fill=color)

def save(im, name):
    im = im.resize((im.size[0]//SCALE, im.size[1]//SCALE), Image.Resampling.LANCZOS)
    im.save(OUT/name, optimize=True)

# 1. Banner
w,h=1600,550
im=new_canvas(w,h,(12,19,31)); draw=D(im)
# gradient
for y in range(h*SCALE):
    r=int(9+(20*y/(h*SCALE))); g=int(16+(25*y/(h*SCALE))); b=int(30+(38*y/(h*SCALE)))
    ImageDraw.Draw(im).line([(0,y),(w*SCALE,y)],fill=(r,g,b))
draw=D(im)
grid_floor(draw,w,h,(35,55,80),190)
draw_rack(draw,70,95,260,300); draw_rack(draw,1240,90,280,310)
# glow lines
for i in range(60):
    random.seed(i)
    x=random.randint(0,w); y=random.randint(210,h-20)
    ellipse(draw,(x-2,y-2,x+2,y+2),fill=(56,222,178))
forklift_side(draw,575,395,1.15)
pallet_iso(draw,1110,368,1.1)
draw_bbox(draw,(990,250,1242,435),(50,230,174),'Pallet ROI')
# pose arrows
arrow(draw,(1110,368),(1195,338),(255,97,97),4); arrow(draw,(1110,368),(1070,295),(84,181,255),4)
text(draw,(1202,322),'x',(255,97,97),24,bold=True); text(draw,(1048,286),'y',(84,181,255),24,bold=True)
# panel text
text(draw,(72,52),'FORKLIFT PALLET LOCALIZATION',(255,255,255),48,bold=True)
text(draw,(76,117),'Open collaboration hub for warehouse perception, pallet pose estimation, and industrial forklift automation.',(195,213,232),24)
rect(draw,(76,162,418,210),fill=(20,38,57),outline=(49,220,167),width=2,radius=20)
text(draw,(100,174),'Dataset & improved code available by email',(49,220,167),21,bold=True)
text(draw,(78,500),'Synthetic visual assets included for public repository presentation; no proprietary industrial data is published here.',(129,153,181),17)
save(add_noise(im,3,3),'forklift-pallet-localization-banner.png')

# 2. Approach scene
w,h=1200,750
im=new_canvas(w,h,(16,24,37)); draw=D(im)
for y in range(h*SCALE):
    ImageDraw.Draw(im).line([(0,y),(w*SCALE,y)], fill=(14,22+int(18*y/(h*SCALE)),35+int(30*y/(h*SCALE))))
draw=D(im)
grid_floor(draw,w,h,(42,64,90),230)
# shelves background
for x in [-40, 910]: draw_rack(draw,x,105,320,250)
# pallet front-ish
pallet_iso(draw,820,488,1.45)
# forklift
forklift_side(draw,185,582,1.28)
# sensors / detection
for r,c in [(145,(53,226,187)),(225,(53,226,187)),(315,(60,136,246))]:
    ellipse(draw,(460-r,486-r,460+r,486+r),outline=c,width=1)
for a in [-23,-10,3,16,29]:
    end=(460+380*math.cos(math.radians(a)),486+380*math.sin(math.radians(a)))
    line(draw,[(460,486),end],(41,139,185),1)
draw_bbox(draw,(648,333,1015,602),(49,220,167),'localized pallet')
arrow(draw,(822,487),(930,446),(255,96,96),4)
arrow(draw,(822,487),(780,392),(86,184,255),4)
text(draw,(936,430),'x',(255,96,96),24,bold=True)
text(draw,(759,383),'y',(86,184,255),24,bold=True)
rect(draw,(70,55,515,145),fill=(12,24,38),outline=(75,103,136),width=1,radius=14)
text(draw,(95,74),'Approach alignment and pallet pose cue',(245,248,255),28,bold=True)
text(draw,(96,112),'Estimated pose: (x, y, yaw) for autonomous fork insertion',(166,190,214),20)
# confidence small card
rect(draw,(855,66,1115,170),fill=(15,30,46),outline=(49,220,167),width=2,radius=14)
text(draw,(878,88),'Pallet confidence',(204,227,240),20,bold=True)
rect(draw,(878,126,1075,146),fill=(34,52,70),outline=None,radius=9)
rect(draw,(878,126,1040,146),fill=(49,220,167),outline=None,radius=9)
text(draw,(1083,122),'0.91',(49,220,167),22,bold=True)
save(add_noise(im,4,10),'forklift-approach-localization.png')

# 3. top-down pose estimation diagram
w,h=1200,750
im=new_canvas(w,h,(236,241,246)); draw=D(im)
# floor tiles
for x in range(0,w,75): line(draw,[(x,0),(x,h)],(218,226,235),1)
for y in range(0,h,75): line(draw,[(0,y),(w,y)],(218,226,235),1)
# heatmap blobs with transparency draw on RGBA
rgba=Image.new('RGBA',im.size,(0,0,0,0)); rd=ImageDraw.Draw(rgba)
for rad,alpha,col in [(310,30,(49,220,167)),(220,55,(49,220,167)),(145,85,(60,136,246)),(80,125,(255,171,64))]:
    rd.ellipse(sc_box((610-rad,365-rad,610+rad,365+rad)),fill=(*col,alpha))
im=Image.alpha_composite(im.convert('RGBA'),rgba).convert('RGB'); draw=D(im)
# path and forklift footprint
line(draw,[(150,610),(290,540),(418,485),(540,427),(610,365)],(60,136,246),5)
for i,p in enumerate([(150,610),(290,540),(418,485),(540,427),(610,365)]):
    ellipse(draw,(p[0]-8,p[1]-8,p[0]+8,p[1]+8),fill=(60,136,246),outline=(255,255,255),width=3)
# pallet top-down rotated rectangle
cx,cy=610,365; angle=18; ww,hh=260,150
pts=[]
for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]:
    x=sx*ww/2; y=sy*hh/2
    ca=math.cos(math.radians(angle)); sa=math.sin(math.radians(angle))
    pts.append((cx+x*ca-y*sa, cy+x*sa+y*ca))
polygon(draw,pts,fill=(167,111,58),outline=(99,66,37))
# slats top down
for off in [-45,0,45]:
    ca=math.cos(math.radians(angle)); sa=math.sin(math.radians(angle))
    p1=(cx-ww/2*ca + off*(-sa), cy-ww/2*sa + off*ca)
    p2=(cx+ww/2*ca + off*(-sa), cy+ww/2*sa + off*ca)
    line(draw,[p1,p2],(231,174,93),10)
# bbox rotated outline
for i in range(len(pts)): line(draw,[pts[i],pts[(i+1)%4]],(28,164,120),4)
# orientation arrow
arrow(draw,(cx,cy),(cx+150*math.cos(math.radians(angle)),cy+150*math.sin(math.radians(angle))),(239,68,68),5)
text(draw,(cx+152*math.cos(math.radians(angle))+8,cy+152*math.sin(math.radians(angle))-6),'yaw',(239,68,68),23,bold=True)
# coordinate axes
arrow(draw,(92,655),(222,655),(239,68,68),4); arrow(draw,(92,655),(92,525),(60,136,246),4)
text(draw,(231,642),'x',(239,68,68),24,bold=True); text(draw,(75,501),'y',(60,136,246),24,bold=True)
# side cards
rect(draw,(50,44,460,153),fill=(255,255,255),outline=(204,214,225),width=2,radius=16)
text(draw,(78,68),'Top-down pallet pose estimation',(25,40,62),28,bold=True)
text(draw,(80,108),'Localization targets: pallet center, fork pockets, yaw angle',(93,111,132),20)
rect(draw,(835,535,1138,675),fill=(255,255,255),outline=(204,214,225),width=2,radius=16)
for i,(c,l) in enumerate([((49,220,167),'ROI heatmap'),((60,136,246),'planned path'),((239,68,68),'orientation')]):
    ellipse(draw,(858,562+i*34,876,580+i*34),fill=c)
    text(draw,(890,555+i*34),l,(65,81,103),20)
save(im,'pallet-pose-estimation-map.png')

# 4. Dataset montage
w,h=1200,750
im=new_canvas(w,h,(14,20,32)); draw=D(im)
rect(draw,(0,0,w,h),fill=(14,20,32))
text(draw,(58,42),'Warehouse perception examples',(245,248,255),34,bold=True)
text(draw,(60,84),'Synthetic public-preview visuals for forklift pallet localization tasks',(153,176,201),20)
# create 4 panels
panels=[(58,135,558,365),(642,135,1142,365),(58,430,558,660),(642,430,1142,660)]
for idx,p in enumerate(panels):
    x1,y1,x2,y2=p
    rect(draw,p,fill=(31,44,62),outline=(74,93,118),width=2,radius=18)
    # panel floor/rack
    for k in range(6):
        yy=y1+40+k*35
        line(draw,[(x1+20,yy),(x2-20,yy)],(49,64,84),1)
    # random pallets
    random.seed(50+idx)
    for j in range(3):
        px=random.randint(x1+70,x2-130); py=random.randint(y1+85,y2-45); s=random.choice([0.45,0.55,0.65])
        pallet_iso(draw,px,py,s)
    # forklift varying
    forklift_side(draw,x1+55+idx*15,y2-42,0.45)
    # detection box in each panel
    bx=x1+random.randint(210,300); by=y1+random.randint(70,110)
    draw_bbox(draw,(bx,by,bx+155,by+105),(49,220,167),None)
    # labels
    rect(draw,(x1+18,y1+16,x1+196,y1+47),fill=(13,25,39),outline=(49,220,167),width=1,radius=9)
    text(draw,(x1+34,y1+22),['front view','low light','dense rack','turning aisle'][idx],(49,220,167),16,bold=True)
    # overlay ID
    text(draw,(x2-112,y2-36),f'sample_{idx+1:02d}',(153,176,201),16)
# footnote
text(draw,(62,704),'Note: Public images here are original synthetic illustrations; industrial datasets/code are shared directly by request.',(130,151,176),18)
save(add_noise(im,5,17),'warehouse-dataset-preview-montage.png')

# 5. simple social card maybe
w,h=1200,630
im=new_canvas(w,h,(10,17,30)); draw=D(im)
for i in range(0,w,40): line(draw,[(i,0),(i,h)],(23,37,58),1)
for i in range(0,h,40): line(draw,[(0,i),(w,i)],(23,37,58),1)
pallet_iso(draw,875,334,1.55); forklift_side(draw,182,455,1.02); draw_bbox(draw,(724,204,1030,452),(49,220,167),'Pallet localization')
text(draw,(64,74),'Forklift Pallet Localization',(255,255,255),46,bold=True)
text(draw,(68,138),'Research, datasets, improved code, and practical guidance for warehouse automation.',(180,204,226),24)
rect(draw,(68,198,514,252),fill=(20,39,58),outline=(49,220,167),width=2,radius=22)
text(draw,(98,213),'Contact: zhuguozhou9@gmail.com',(49,220,167),22,bold=True)
text(draw,(68,552),'Advancing industrial pallet positioning through open collaboration.',(143,166,190),22)
save(add_noise(im,3,26),'social-card.png')
