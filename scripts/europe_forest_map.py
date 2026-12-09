import json, sys
import geopandas as gpd, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Rectangle
from shapely.geometry import box

S='/tmp/claude-0/s/612487915649/scratchpad/'
lang=sys.argv[1]
fp=S+'font/Dachi The Lynx - Regular.otf'
fm.fontManager.addfont(fp); fam=fm.FontProperties(fname=fp).get_name()
plt.rcParams['font.family']=fam

d=json.load(open(S+'wb.json'))[1]
val={}
for r in sorted(d,key=lambda r:r['date']):
    if r['value'] is not None: val[r['countryiso3code']]=r['value']

w=gpd.read_file(S+'ne/ne_50m_admin_0_countries.shp')
w['code']=w['ADM0_A3'].replace({'SDS':'SSD','PSX':'PSE'})
europe=set('ALB AND AUT BEL BGR BIH BLR CHE CYP CZE DEU DNK ESP EST FIN FRA GBR GRC HRV HUN IRL ISL ITA KOS LIE LTU LUX LVA MCO MDA MKD MLT MNE NLD NOR POL PRT ROU RUS SMR SRB SVK SVN SWE UKR VAT TUR GEO ARM AZE'.split())
w['eu']=w['code'].isin(europe)
w['v']=w['code'].map(val)
crs='+proj=laea +lat_0=53 +lon_0=17 +units=m'
from shapely.geometry import Polygon
from shapely.ops import unary_union
# Crimea -> Ukraine
ru=w.loc[w.code=='RUS','geometry'].iloc[0]; ua_i=w.index[w.code=='UKR'][0]
cri=[g for g in ru.geoms if 32<g.centroid.x<36.8 and 44<g.centroid.y<46.3 and g.area>0.5]
w.loc[w.code=='RUS','geometry']=gpd.GeoSeries([unary_union([g for g in ru.geoms if g not in cri])]).values
w.loc[ua_i,'geometry']=unary_union([w.loc[ua_i,'geometry']]+cri)
print('crimea parts',len(cri))
w=w.to_crs(crs)
xmin,xmax,ymin,ymax=-2550000,3300000,-2250000,2400000
frame=box(xmin,ymin,xmax,ymax)
w=w[w.intersects(frame)].copy(); w['geometry']=w.intersection(frame)

bins=[0,10,20,30,40,50,60,70,100]
cols=['#f3f9e8','#d5ecb4','#addd8e','#78c679','#41ab5d','#238443','#006837','#00402a']
cmap=ListedColormap(cols); norm=BoundaryNorm(bins,cmap.N)
BG='#eef3f6'; INK='#1f3324'

fig=plt.figure(figsize=(12,11.9),dpi=200); fig.patch.set_facecolor('white')
ax=fig.add_axes([0.03,0.1,0.94,0.78]); ax.set_facecolor(BG)
w[~w.eu].plot(ax=ax,color='#dedfdb',edgecolor='white',linewidth=0.5)
nd=w[w.eu & w.v.isna()]
nd.plot(ax=ax,color='#e7e7e2',edgecolor='#9aa39a',hatch='////',linewidth=0.4)
w[w.eu & w.v.notna()].plot(ax=ax,column='v',cmap=cmap,norm=norm,edgecolor='white',linewidth=0.6)
ax.set_xlim(xmin,xmax); ax.set_ylim(ymin,ymax); ax.set_xticks([]); ax.set_yticks([]); ax.set_xlabel(''); ax.set_ylabel('')
for s in ax.spines.values(): s.set_color('#c9d3d8')

# labels
skip={'VAT','SMR','MCO','LIE','AND','LUX','MLT','KOS'}
nudge_ll={'RUS':(42,58),'NOR':(9,61.5),'SWE':(15,62.5),'FIN':(26.5,63),'GBR':(-1.6,52.6),'GRC':(22,39.4),
 'ITA':(13.5,42.6),'HRV':(16.3,45.35),'NLD':(5.7,52.2),'BEL':(4.6,50.6),'DNK':(9.2,56.1),'CYP':(33,35),
 'MNE':(19.25,42.75),'ALB':(20.05,41.0),'MKD':(21.7,41.6),'SVN':(14.7,46.2),'ARM':(45,40.3),'AZE':(47.7,40.3),
 'GEO':(43.5,42.1),'TUR':(34,39),'MDA':(28.5,47.2),'PRT':(-8,39.7),'IRL':(-8,53.2),'EST':(25.8,58.7),'LVA':(25.5,56.9),
 'LTU':(23.8,55.3),'CHE':(8.1,46.8),'HUN':(19.3,47.1),'SRB':(20.8,44.0),'BIH':(17.8,44.2),'ESP':(-3.7,40),'FRA':(2.4,46.8)}
import pyproj
tr=pyproj.Transformer.from_crs('EPSG:4326',crs,always_xy=True)
nudge={k:tr.transform(*v) for k,v in nudge_ll.items()}
for _,r in w[w.eu & w.v.notna()].iterrows():
    if r.code in skip: continue
    if r.code in nudge and nudge[r.code]: x,y=nudge[r.code]
    else:
        p=r.geometry.representative_point(); x,y=p.x,p.y
    v=r.v; c='white' if v>=40 else INK
    ax.text(x,y,f'{v:.0f}%',ha='center',va='center',fontsize=10.5 if r.geometry.area>4e10 else 8,color=c,
            fontweight='bold',zorder=5)

# small-state box
small=[('LIE','Liechtenstein','ლიხტენშტაინი'),('AND','Andorra','ანდორა'),('LUX','Luxembourg','ლუქსემბურგი'),
       ('MLT','Malta','მალტა'),('MCO','Monaco','მონაკო'),('SMR','San Marino','სან-მარინო')]
T={'ka':dict(title='ტყით დაფარული ტერიტორია ევროპასა და კავკასიაში',
             sub='ტყის ფართობი, % ქვეყნის ხმელეთის ფართობიდან · 2023',
             src='წყარო: მსოფლიო ბანკი / FAO, ტყის რესურსების შეფასება (AG.LND.FRST.ZS)',
             nd='მონაცემი არ არის', small='მცირე ქვეყნები', tfs=19),
       'en':dict(title='Forest Cover in Europe and the Caucasus',
             sub='Forest area as % of land area · 2023',
             src='Source: World Bank / FAO Global Forest Resources Assessment (AG.LND.FRST.ZS)',
             nd='No data', small='Small states')}[lang]
bx=ax.inset_axes([0.012,0.012,0.37,0.125]); bx.set_facecolor((1,1,1,0.9)); bx.set_xticks([]); bx.set_yticks([])
for sp in bx.spines.values(): sp.set_color('#c9d3d8')
bx.set_xlim(0,1); bx.set_ylim(0,1)
bx.text(0.04,0.83,T['small'],fontsize=10.5,color=INK,va='center')
for i,(c,en,ka) in enumerate(small):
    v=val.get(c); col,row=i//3,i%3; x0=0.03+col*0.52; y=0.6-row*0.22
    bx.add_patch(Rectangle((x0,y-0.07),0.045,0.14,color=cmap(norm(v)),ec='#aaa',lw=0.4))
    bx.text(x0+0.06,y,ka if lang=='ka' else en,fontsize=8,va='center',color=INK)
    bx.text(x0+0.45,y,f'{v:.0f}%',fontsize=8.5,va='center',ha='right',color=INK)

fig.text(0.03,0.945,T['title'],fontsize=T.get('tfs',27),color=INK,fontweight='bold')
fig.text(0.03,0.912,T['sub'],fontsize=15,color='#4a6250')
# legend
lx,ly,lw,lh=0.03,0.058,0.075,0.018
for i,c in enumerate(cols):
    fig.patches.append(Rectangle((lx+i*lw,ly),lw,lh,transform=fig.transFigure,color=c,ec='white',lw=1))
for i,b in enumerate(bins):
    lab=f'{b}%' if b<100 else ''
    fig.text(lx+i*lw,ly-0.006,lab,ha='center',va='top',fontsize=11,color=INK)
fig.text(lx+8*lw,ly-0.006,'100%',ha='center',va='top',fontsize=11,color=INK)
nx=lx+8*lw+0.04
fig.patches.append(Rectangle((nx,ly),0.03,lh,transform=fig.transFigure,facecolor='#e7e7e2',ec='#9aa39a',hatch='////',lw=0.5))
fig.text(nx+0.037,ly+lh/2,T['nd'],va='center',fontsize=11,color=INK)
fig.text(0.03,0.018,T['src'],fontsize=9.5,color='#6b7d70')
out=f'/home/user/-/europe_forest_cover_{lang}.png'
fig.savefig(out,dpi=200); print(out)
