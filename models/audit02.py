"""Independent downside reconstruction. Keep original M02 as audit trail."""
from M02 import inputs, write,calc
from math import ceil
from itertools import product
from collections import Counter
def revised(k,n,case):
    a=inputs[k]
    s=calc(k,n)
    own=case=='owned'
    # edible cost components and ingredient-specific yields
    yields={'A':[.98,.84,.87,.99,.87,1],'B':[.97,.84,.87,.99,.87,1],
            'C':[.93,.79,.78,.98,.78,1],'D':[.98,.84,.87,.99,.87,1]}
    raw=sum(x/y for x,y in zip([45,85,25,15,55,20],yields['D' if k=='L' else k]))
    lost=s['miss_machine']
    if case=='peak':
        # expected lost operating hours, all at peak up to 2h; no double counting
        lost=min(2,(1-s['availability'])*12)*min(a['capacity'],24)
    sold=120-s['miss_peak']-lost
    # all feasible orders committed before outage, uniform planned waste
    lots=(120-s['miss_peak'])/.93
    line=lots*n/1400
    if own: line=ceil(line)
    plant=a['plant_man']*10000
    dep=plant*line/1800/n
    # remove 4 yen maintenance embedded in processing if owned, replace with daily minimum
    factory=lots*(a['process']-(4 if own else 0)+a['upstream_min']*30)
    if own: factory=max(factory,lots*(a['process']-4)+8*1800*line/n)+5600*line/n
    fixed=s['rent']+s['service']+s['store_dep']+s['route']+s['local_remote']+a['remote_hours']*1800
    extra=40 if case=='dual' and k in 'DL' else 0
    cost=fixed+factory+dep+lots*(raw+extra+sum(a[x] for x in ['energy','water','cold','pack','freight','stock']))
    assert 0<sold<=120 and lots>=sold
    return dict(test=case,stores=n,k=k,sold=sold,committed=lots,loss_extra=lost,
        raw=raw,plant_daily=dep+factory,total=cost,unit=cost/sold,profit=1100*sold-cost)
rows=[]
for case,n in product(['corrected','dual','peak','owned'],[1,10,100,1000]):
    group=[revised(k,n,case) for k in inputs]
    rows.extend(group)
    if n==1: print(case,[(r['k'],round(r['unit']),round(r['profit'])) for r in group])
write('audit',rows)
