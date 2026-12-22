"""Alternative assumptions, one outlet. Run python3 models/stress02.py."""
from M02 import calc, inputs, write
from collections import Counter
def stress():
    cases={'standard':{},'A-contract':{'A':{'process':-40}},'B-contract':{'B':{'process':-30,'freight':-10}},
           'D-cleaning':{'D':{'store_hours':3}},
           'C-modular':{'C':{'store_man':-2200,'capacity':13,'repair_hr':-12,'store_hours':-2,'yield_rate':.09,'service_rate':-.04}},
           'supplier-shock':{k:{'freight':130} for k in 'ABDL'}}
    for label,delta in cases.items():
        orig={k:v.copy() for k,v in inputs.items()}
        try:
            for k,row in delta.items():
                for field,value in row.items(): inputs[k][field]+=value
            scores={k:calc(k) for k in inputs}
            best=max(scores,key=lambda k:scores[k]['profit'])
            for k,r in scores.items():
                yield dict(case=label,k=k,cost=r['unit_cost'],profit=r['profit'],sold=r['sold'],best=best,
                    premium_to_leader=(scores[best]['profit']-r['profit'])/r['sold'])
        finally:
            inputs.update(orig)
if __name__=='__main__':
    rows=list(stress()); write('stress',rows)
    print([(r['case'],r['best'],round(r['profit']),round(r['premium_to_leader'],1)) for r in rows if r['k']=='C'])
    for x,y in [('D','L'),('C','L'),('D','A'),('D','B')]:
        diff=lambda w: calc(x,wage=w)['profit']-calc(y,wage=w)['profit']
        print(x,y,'wage',-diff(0)/(diff(1)-diff(0)),'delta',diff(1800))
