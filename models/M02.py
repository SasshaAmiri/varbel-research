"""P02 estimates, JPY, 360 trading days. Standard library only."""
import csv
from pathlib import Path
from itertools import product
from math import ceil
P=Path(__file__).resolve().parents[1]/'data'
with (P/'input-02.csv').open() as f:
    inputs={r.pop('type'):{k:float(v) for k,v in r.items()} for r in csv.DictReader(f)}
base=dict(q=120,wage=1800,cap=1,freight=1,util=.7,life=5,fail=1,repair=1,waste=0,price=1100,extra=0,outage=0)
scenarios={'base':base,'up':dict(base,q=150,wage=1400,cap=.8,freight=.7,util=.9,life=7,fail=.5,repair=.5,waste=-.03,price=1200),
           'down':dict(base,q=75,wage=2200,cap=1.3,freight=1.6,util=.4,life=4,fail=2,repair=2,waste=.06,price=900)}
ranges=dict(q=[60,90,150,180,240],wage=[300,600,1200,2400,3000],cap=[.6,.8,1.3,1.6],freight=[.5,1.5,2,3,5],util=[.3,.5,.9],life=[3,4,7,10],fail=[.5,2,4],repair=[.5,2,4],waste=[-.03,.03,.08],price=[800,900,1200,1400],extra=[2,4,6],outage=[1,3,7])

def calc(k,n=1,mode='demand',**changes):
    a=inputs[k]; s=base|changes; q=s['q']; w=s['wage']; p=s['price']
    speed=a['capacity']
    downtime=a['fail_month']*s['fail']*a['repair_hr']*s['repair']/360
    uptime=(1-downtime)*(1-s['outage']/30)
    limit=min(q*.4,2*speed)+min(q*.6,10*speed)
    sold=limit*uptime
    if mode=='equal':
        if q*.4>speed*2*uptime or q*.6>speed*10*uptime:
            return None
        sold=q
    store=a['store_man']*10000*s['cap']
    plant=a['plant_man']*10000*s['cap']
    life=360*s['life']
    lots=sold/(1-a['waste']-s['waste'])
    # Existing supplier pools capacity. Dedicated counterfactual sizes to actual throughput.
    allocation=lots/(2000*s['util'])
    lines=ceil(n*lots/(2000*s['util']))
    if mode=='dedicated':
        allocation=lines/n
    network=store*n+plant*allocation*n
    route=a['route']/min(n,5)*s['freight']
    hours=a['store_hours']+a['remote_hours']+s['extra']
    fixed=dict(rent=10000,store_dep=store/life,service=store*a['service_rate']/360,
               local_remote=hours*w,route=route)
    upstream=a['upstream_min']*w/60
    variable=dict(material=245/a['yield_rate'],process=a['process'],up_labor=upstream,
        energy=a['energy'],water=a['water'],cold=a['cold'],pack=a['pack'],
        freight=a['freight']*s['freight'],stock=a['stock'])
    unit=sum(variable.values())
    dep=plant*allocation/life
    total=sum(fixed.values())+unit*lots+dep
    profit=sold*p-total
    # Contract factory charges depreciation as part of price. Owned lines add back depreciation.
    cash=profit+fixed['store_dep']+(dep if mode=='dedicated' else 0)
    investment=network if mode=='dedicated' else store*n
    margin=p-(unit+plant/life/(2000*s['util']))/(1-a['waste']-s['waste'])
    break_even=sum(fixed.values())/margin if margin>0 and mode!='dedicated' else None
    return dict(type=k,stores=n,mode=mode,**s,sold=sold,capacity=speed,availability=uptime,
        load=sold/(speed*12*uptime),miss_peak=q-limit if mode!='equal' else 0,
        miss_machine=limit*downtime if mode!='equal' else 0,
        miss_supply=limit*(1-downtime)*s['outage']/30 if mode!='equal' else 0,
        lost_contribution=(q-sold)*margin if mode!='dedicated' else None,
        hours=hours+lots*a['upstream_min']/60,store_yen=store,owner_yen=investment,
        chain_yen=network,plant_lines=allocation*n,**fixed,**{'per_'+i:v for i,v in variable.items()},
        plant_dep=dep,waste_cost=unit*(lots-sold),unit_cost=total/sold,profit=profit,
        break_even_sold=break_even,years=investment/n/(360*cash) if cash>0 else None)

def write(name,rows):
    with (P/(name+'-02.csv')).open('w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        for i,r in enumerate(rows):
            if not i: out.writerow(r)
            out.writerow([round(x,4) if isinstance(x,float) else x for x in r.values()])

def main():
    cases=[]
    for n,k in product([1,10,100,1000],inputs):
        for label,params in scenarios.items():
            for mode in ['demand','dedicated']:
                r=calc(k,n,mode,**params)
                assert abs(r['profit']-r['sold']*(r['price']-r['unit_cost']))<1e-6
                cases.append(dict(scenario=label,**r))
        cases.append(dict(scenario='matched',**calc(k,n,'equal',q=80)))
    write('results',cases)
    write('sensitivity',(dict(axis=axis,**calc(k,n,**{axis:x})) for n,k in product([1,10,100,1000],inputs)
        for axis,values in ranges.items() for x in values))
    grid=[]
    for q,w,fr in product([60,90,120,150,200],[300,900,1800,2700],[.5,1,2,4]):
        profits={k:calc(k,q=q,wage=w,freight=fr)['profit'] for k in inputs}
        best=max(profits,key=profits.get)
        grid.append(dict(q=q,wage=w,freight=fr,**profits,choice=best if profits[best]>0 else 'stop'))
    write('grid',grid)
    for k in inputs:
        r=calc(k)
        assert abs(r['miss_peak']+r['miss_machine']+r['sold']-120)<1e-6
        assert calc(k,mode='equal',q=120) is None if k=='C' else True
        print(k,*[round(r[x],2) if r[x]!=None else '-' for x in ['sold','hours','unit_cost','profit','break_even_sold','years','load']],*[round(calc(k,**v)['profit']) for v in scenarios.values()],round(calc(k,mode='equal',q=80)['unit_cost']))
if __name__=='__main__': main()
