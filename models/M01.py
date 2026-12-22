"""仮定のみ。リポジトリ直下から python3 models/M01.py"""
import csv,itertools
from pathlib import Path
# 万円、店内h、店外h、店外非労務費、保守洗浄光熱、食/h、可用率
types={'有人':(400,25,2,1000,2000,32,.998),'少人数':(800,15,3,1500,3000,30,.995),'自律':(2200,1,6,3000,6000,24,.97)}
def calc(k,q=120,w=1800,a=.97,I=2200,extra=0,p=800):
    cap,on,off,route,maint,speed,u=types[k]
    if k=='自律': cap,u,off=I,a,off+extra
    feasible=min(.4*q,2*speed)+min(.6*q,10*speed)
    n=feasible*u
    cost=n*320+(on+off)*w+route+maint+10000+cap*10000/1800
    return [n,q-feasible,(1-u)*feasible*(p-320),n/(12*speed*u),on+off,off*w+route,cost/n,n*p-cost,n*p-cost+cap*10000/1800]
def write(name,rows):
    with open(Path('data')/(name+'-01.csv'),'w',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows([[round(x,3) if isinstance(x,float) else x for x in r] for r in rows])
write('base',[['方式','販売','ピーク等逸失食','停止逸失粗利','負荷率','総人時','店外費','円毎食','日利益','償却前']]+[[k,*calc(k)] for k in types])
rows=[['需要','円毎時','自律可用率','自律万円','追加店外h','自律利益','少人数利益','差額','逆転時給','許容自律万円','増分回収年','必要可用率']]
for q,w,a,I,e in itertools.product([60,90,120,130,140,150,180,240],[1200,1800,2400,3000],[.85,.95,.97,.995],[1400,2200,3200],[0,3,6]):
    x=calc('自律',q,w,a,I,e)
    y=calc('少人数',q,w)
    d=x[-2]-y[-2]
    gain=x[-1]-y[-1]
    rows.append([q,w,a,I,e,x[-2],y[-2],d,w-d/(11-e),I+d*1800/10000,(I-800)*10000/(360*gain) if gain>0 else '回収不能',a-d/(480*x[0]/a)])
write('sensitivity',rows)
for q in range(1,1001):
    r=calc('自律',q)[-2]
    if r>0 and r>calc('少人数',q)[-2]: print(q,end=' ')
