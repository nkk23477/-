"""Facebook 4:5 (1080x1350) version of the forest-cover map. Usage: python3 europe_forest_fb.py DATA_DIR OUT_PREFIX
DATA_DIR holds: font/Dachi The Lynx - Regular.otf, wb.json (World Bank AG.LND.FRST.ZS), ne/ne_50m_admin_0_countries.shp"""
import json, sys
import geopandas as gpd, numpy as np, matplotlib, pyproj
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Rectangle
from shapely.geometry import box
from shapely.ops import unary_union

S=sys.argv[1].rstrip('/')+'/'; OUT=sys.argv[2]
fp=S+'font/Dachi The Lynx - Regular.otf'
fm.fontManager.addfont(fp); fam=fm.FontProperties(fname=fp).get_name()
plt.rcParams['font.family']=fam; plt.rcParams['svg.fonttype']='none'
W,H,DPI=1080,1350,100
px=lambda p:p*72/DPI                      # pixel size -> points
fx=lambda x:x/W; fy=lambda y:1-y/H         # pixel coords -> figure coords

d=json.load(open(S+'wb.json'))[1]
val={}
for r in sorted(d,key=lambda r:r['date']):
    if r['value'] is not None: val[r['countryiso3code']]=r['value']

w=gpd.read_file(S+'ne/ne_50m_admin_0_countries.shp')
w['code']=w['ADM0_A3']
europe=set('ALB AND AUT BEL BGR BIH BLR CHE CYP CZE DEU DNK ESP EST FIN FRA GBR GRC HRV HUN IRL ISL ITA KOS LIE LTU LUX LVA MCO MDA MKD MLT MNE NLD NOR POL PRT ROU RUS SMR SRB SVK SVN SWE UKR VAT TUR GEO ARM AZE'.split())
w['eu']=w['code'].isin(europe); w['v']=w['code'].map(val)
# Crimea -> Ukraine
ru=w.loc[w.code=='RUS','geometry'].iloc[0]; ua=w.index[w.code=='UKR'][0]
cri=[g for g in ru.geoms if 32<g.centroid.x<36.8 and 44<g.centroid.y<46.3 and g.area>0.5]
w.loc[w.code=='RUS','geometry']=gpd.GeoSeries([unary_union([g for g in ru.geoms if g not in cri])]).values
w.loc[ua,'geometry']=unary_union([w.loc[ua,'geometry']]+cri)
crs='+proj=laea +lat_0=53 +lon_0=17 +units=m'
w=w.to_crs(crs); tr=pyproj.Transformer.from_crs('EPSG:4326',crs,always_xy=True)

# layout (pixels)
MAP=(18,330,1062,1190)                     # x0,y0,x1,y1 inside the frame
aw,ah=MAP[2]-MAP[0],MAP[3]-MAP[1]
xmin,xmax=-2420000,2840000; ycen=200000
hh=(xmax-xmin)*ah/aw/2; ymin,ymax=ycen-hh,ycen+hh
frame=box(xmin,ymin,xmax,ymax)
w=w[w.intersects(frame)].copy(); w['geometry']=w.intersection(frame)

bins=[0,10,20,30,40,50,60,70,100]
cols=['#f3f9e8','#d5ecb4','#addd8e','#78c679','#41ab5d','#238443','#006837','#00402a']
cmap=ListedColormap(cols); norm=BoundaryNorm(bins,cmap.N)
DEEP='#0f3a23'; ACC='#2f7a4c'; SEA='#e1ecf1'; LAND='#d9dbd5'

fig=plt.figure(figsize=(W/DPI,H/DPI),dpi=DPI)
bg=fig.add_axes([0,0,1,1]); bg.axis('off')
g=np.linspace(0,1,256)[:,None]
bg.imshow(g,aspect='auto',extent=[0,1,0,1],cmap=matplotlib.colors.LinearSegmentedColormap.from_list('w',['#f5faf2','#eaf4e5','#f2f8ef']))
ax=fig.add_axes([fx(MAP[0]),fy(MAP[3]),aw/W,ah/H]); ax.set_facecolor(SEA)
w[~w.eu].plot(ax=ax,color=LAND,edgecolor='white',linewidth=0.4)
w[w.eu & w.v.isna()].plot(ax=ax,color='#e7e7e2',edgecolor='#9aa39a',hatch='////',linewidth=0.3)
w[w.eu & w.v.notna()].plot(ax=ax,column='v',cmap=cmap,norm=norm,edgecolor='white',linewidth=0.5)
ax.set_xlim(xmin,xmax); ax.set_ylim(ymin,ymax); ax.axis('off')

# country labels at (lon,lat)
pos={'RUS':(42,57),'NOR':(8.4,61.2),'SWE':(15.2,63.3),'FIN':(26.8,63.5),'GBR':(-1.7,52.6),'IRL':(-8,53.2),'ISL':(-18.7,64.9),
 'FRA':(2.4,46.8),'ESP':(-3.7,40),'PRT':(-8,39.6),'DEU':(10.3,51.1),'POL':(19.3,52.1),'UKR':(31.5,49.2),'BLR':(28,53.5),
 'ITA':(10.4,44.95),'TUR':(34,39),'ROU':(24.8,45.9),'BGR':(25.3,42.75),'GRC':(22.0,39.3),'SRB':(20.9,44.0),
 'CZE':(15.3,49.8),'AUT':(14.2,47.5),'HUN':(19.4,47.1),'SVK':(19.6,48.75),'LTU':(23.9,55.3),'LVA':(25.6,56.9),'EST':(25.8,58.7),
 'GEO':(43.6,42.15),'AZE':(47.9,40.3),'BIH':(17.8,44.25),'CHE':(8.1,46.75),'DNK':(9.2,56.1),'HRV':(17.1,45.45),'MKD':(21.7,41.6)}
call={  # tiny countries: label in open sea, thin line to the country
 'NLD':((3.0,54.3),(5.6,52.4)),'BEL':((-0.3,50.4),(4.5,50.6)),'SVN':((13.9,43.9),(14.8,46.1)),
 'MNE':((17.3,42.65),(19.25,42.8)),'ALB':((18.75,41.15),(19.9,41.0)),
 'MDA':((30.9,44.9),(28.5,47.3)),'ARM':((44.6,38.4),(44.9,40.3)),'CYP':((33.0,34.0),(33.1,35.0))}
for k,(lo,la) in pos.items():
    x,y=tr.transform(lo,la); v=val[k]; big=w.loc[w.code==k].geometry.area.sum()>9e10
    ax.text(x,y,f'{v:.0f}%',ha='center',va='center',fontsize=px(26 if big else 18),color='white' if v>=40 else DEEP,zorder=6)
for k,((lo,la),(tlo,tla)) in call.items():
    x,y=tr.transform(lo,la); tx,ty=tr.transform(tlo,tla)
    ax.plot([x,tx],[y,ty],color=DEEP,lw=0.9,zorder=5,solid_capstyle='round')
    ax.plot([tx],[ty],'o',ms=3,color=DEEP,zorder=5)
    ax.text(x,y,f'{val[k]:.0f}%',ha='center',va='center',fontsize=px(18),color=DEEP,zorder=6,
            bbox=dict(boxstyle='round,pad=0.15',fc=SEA,ec='none'))

# small states as two text lines under the map
sm=[('LIE','ლიხტენშტაინი'),('AND','ანდორა'),('LUX','ლუქსემბურგი'),('MLT','მალტა'),('MCO','მონაკო'),('SMR','სან-მარინო')]
line=lambda part:' · '.join(f'{n} {val[c]:.0f}%' for c,n in part)
fig.text(fx(80),fy(1216),'მცირე ქვეყნები: '+line(sm[:3]),fontsize=px(17),color=ACC,va='baseline')
fig.text(fx(80),fy(1240),line(sm[3:]),fontsize=px(17),color=ACC,va='baseline')

# title, subtitle (logo area x880-1040, y54-214 left free)
fig.text(fx(80),fy(128),'ტყით დაფარული',fontsize=px(66),color=DEEP,va='baseline')
fig.text(fx(80),fy(204),'ტერიტორია',fontsize=px(66),color=DEEP,va='baseline')
fig.text(fx(80),fy(250),'ტყის ფართობი, % ქვეყნის ხმელეთის ფართობიდან · 2023',fontsize=px(21),color=ACC,va='baseline')
lx,ly,lw_,lh=80,268,80,20
for i,c in enumerate(cols):
    fig.patches.append(Rectangle((fx(lx+i*lw_),fy(ly+lh)),lw_/W,lh/H,transform=fig.transFigure,fc=c,ec='white',lw=1))
for i,b in enumerate(bins):
    fig.text(fx(lx+i*lw_),fy(ly+lh+14),f'{b}%',ha='center',va='center',fontsize=px(15),color=DEEP)
nx=lx+8*lw_+34
fig.patches.append(Rectangle((fx(nx),fy(ly+lh)),28/W,lh/H,transform=fig.transFigure,fc='#e7e7e2',ec='#9aa39a',hatch='////',lw=0.5))
fig.text(fx(nx+36),fy(ly+lh/2),'მონაცემი არ არის',fontsize=px(15),color=DEEP,va='center')
# source
fig.text(fx(80),fy(1282),'წყარო: მსოფლიო ბანკი / FAO, 2023',fontsize=px(19),color=DEEP,alpha=0.85,va='baseline')
# frame on top
fig.patches.append(Rectangle((fx(9),fy(1341)),1062/W,1332/H,transform=fig.transFigure,fill=False,ec=DEEP,lw=px(18),zorder=20))
fig.savefig(OUT+'.png',dpi=DPI); fig.savefig(OUT+'@2x.png',dpi=DPI*2); fig.savefig(OUT+'.svg')
print(OUT)
