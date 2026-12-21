import csv, statistics as st
from datetime import datetime
from collections import defaultdict
FAC={"Wonka Bar - Nutty Crunch Surprise":"Lot's O' Nuts","Wonka Bar - Fudge Mallows":"Lot's O' Nuts","Wonka Bar -Scrumdiddlyumptious":"Lot's O' Nuts","Wonka Bar - Milk Chocolate":"Wicked Choccy's","Wonka Bar - Triple Dazzle Caramel":"Wicked Choccy's","Laffy Taffy":"Sugar Shack","SweeTARTS":"Sugar Shack","Nerds":"Sugar Shack","Fun Dip":"Sugar Shack","Fizzy Lifting Drinks":"Sugar Shack","Everlasting Gobstopper":"Secret Factory","Hair Toffee":"The Other Factory","Lickable Wallpaper":"Secret Factory","Wonka Gum":"Secret Factory","Kazookles":"The Other Factory"}
f=lambda s:datetime.strptime(s,'%d-%m-%Y')
rows=list(csv.DictReader(open('nassau.csv',encoding='utf-8-sig')))
for r in rows: r['lt']=(f(r['Ship Date'])-f(r['Order Date'])).days; r['fac']=FAC[r['Product Name']]
def agg(key):
    g=defaultdict(list)
    for r in rows:g[key(r)].append(r['lt'])
    return {k:(len(v),st.mean(v),st.pstdev(v)) for k,v in g.items()}
thr=sorted(r['lt'] for r in rows)[int(len(rows)*.75)]
print('P75 threshold',thr)
routes=agg(lambda r:(r['fac'],r['State/Province']))
big={k:v for k,v in routes.items() if v[0]>=30}
rk=sorted(big.items(),key=lambda x:x[1][1])
print('routes>=30 orders:',len(big),'of',len(routes))
print('TOP10',[(k,v[0],round(v[1])) for k,v in rk[:10]])
print('BOT10',[(k,v[0],round(v[1])) for k,v in rk[-10:]])
print('FACTORY',{k:(v[0],round(v[1])) for k,v in agg(lambda r:r['fac']).items()})
s=agg(lambda r:r['State/Province']); sb={k:v for k,v in s.items() if v[0]>=50}
sr=sorted(sb.items(),key=lambda x:x[1][1]); print('STATE fastest',[(k,v[0],round(v[1])) for k,v in sr[:5]]); print('STATE slowest',[(k,v[0],round(v[1])) for k,v in sr[-5:]])
print('MODE',{k:(v[0],round(v[1],1)) for k,v in agg(lambda r:r['Ship Mode']).items()})
dm=defaultdict(lambda:[0,0.0,0.0])
for r in rows: d=dm[r['Ship Mode']];d[0]+=1;d[1]+=float(r['Sales']);d[2]+=float(r['Gross Profit'])
print('MODE econ',{k:(v[0],round(v[1]/v[0],2),round(v[2]/v[1],3)) for k,v in dm.items()})
