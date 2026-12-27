# Independent pandas recheck of the SQL answers. Run from the dataset folder.
import pandas as pd
r=pd.read_csv('orders.csv')
z=r.created_at.str.endswith('Z')
r['ts']=pd.to_datetime(r.created_at.str.rstrip('Z').str.replace('T',' '))+pd.to_timedelta(z*330,unit='min')
d=r.drop_duplicates(['order_id','status'])
o=d[(d.status=='DELIVERED')&~d.is_test].copy()
f=d[(d.status=='REFUNDED')&~d.is_test]
o['refund']=o.order_id.map((-f.set_index(f.order_id.str.replace('-R$','',regex=True)).gmv).groupby(level=0).sum()).fillna(0)
p=o[o.ts>='2026-09-28'].copy(); p['night']=p.ts.dt.hour<4
rider=pd.read_csv('cost_rider_by_hour.csv').set_index('hour').rider_cost_per_order
p['cm']=.22*(p.gmv-p.discount)+p.delivery_fee-p.ts.dt.hour.map(rider)-7
g=p.groupby('night')
print('Q1',len(o),'Q3',round(100*p.night.mean(),2),'Q10',len(r)-len(d),'Q11',z.sum())
print('Q4',g.gmv.mean().round(2).to_dict())
print('Q5',(p.delivered_minutes<=p.promised_minutes).groupby(p.night).mean().mul(100).round(2).to_dict())
print('Q6 night',round((p[p.night].cm.sum()-2300*16*56)/p.night.sum(),2),'day',round(p[~p.night].cm.mean(),2))
print('Q8',round(100*(p[p.night].groupby('customer_id').size()>=2).mean(),2))
print('Q9',(100*g.refund.sum()/g.gmv.sum()).round(2).to_dict())
net=p.gmv-p.refund; print('Q2',net.groupby(p.city.str.strip().str.lower()).sum().round(0).to_dict())
e=pd.read_csv('experiment_assignment.csv')
n=p[p.night].groupby('customer_id').size()
print('Q12',e.customer_id.map(n).fillna(0).groupby(e.experiment_group).mean().round(4).to_dict())
