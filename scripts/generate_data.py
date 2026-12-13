from pathlib import Path
import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parents[1] / 'data'
OUT.mkdir(exist_ok=True)
rng = np.random.default_rng(42)
N_CUSTOMERS, N_SESSIONS = 1200, 9000
start, end = pd.Timestamp('2024-01-01'), pd.Timestamp('2025-12-31')
customers = pd.DataFrame({'customer_id': [f'C{i:05d}' for i in range(1,N_CUSTOMERS+1)],
 'signup_date': start + pd.to_timedelta(rng.integers(0,(end-start).days,size=N_CUSTOMERS),unit='D'),
 'channel': rng.choice(['Organic','Paid Search','Social','Email','Referral'],N_CUSTOMERS,p=[.30,.24,.20,.16,.10]),
 'region': rng.choice(['South','North','West','East','Central'],N_CUSTOMERS)})
customers.to_csv(OUT/'customers.csv',index=False)
events, orders, items = [], [], []
order_num=1
for i in range(N_SESSIONS):
    cid = rng.choice(customers.customer_id)
    t = start + pd.Timedelta(days=int(rng.integers(0,(end-start).days)), minutes=int(rng.integers(0,1440)))
    sid=f'S{i+1:06d}'
    events.append([f'E{len(events)+1:07d}',sid,cid,t,'product_view','web' if rng.random()<.65 else 'mobile'])
    if rng.random()<.42:
        t+=pd.Timedelta(minutes=int(rng.integers(1,30))); events.append([f'E{len(events)+1:07d}',sid,cid,t,'add_to_cart','web'])
        if rng.random()<.68:
            t+=pd.Timedelta(minutes=int(rng.integers(1,20))); events.append([f'E{len(events)+1:07d}',sid,cid,t,'checkout_started','web'])
            if rng.random()<.58:
                t+=pd.Timedelta(minutes=int(rng.integers(1,15))); events.append([f'E{len(events)+1:07d}',sid,cid,t,'purchase','web'])
                oid=f'O{order_num:06d}'; order_num+=1; val=round(float(rng.lognormal(3.5,.7)),2)
                orders.append([oid,cid,t,val,'completed',sid]); items.append([oid,rng.choice(['Home','Fashion','Electronics','Beauty','Sports']),int(rng.integers(1,5)),val])
            elif rng.random()<.35:
                orders.append([f'O{order_num:06d}',cid,t,0.0,'cancelled',sid]); order_num+=1
pd.DataFrame(events,columns=['event_id','session_id','customer_id','event_time','event_type','device']).to_csv(OUT/'events.csv',index=False)
pd.DataFrame(orders,columns=['order_id','customer_id','order_date','order_value','status','session_id']).to_csv(OUT/'orders.csv',index=False)
pd.DataFrame(items,columns=['order_id','category','quantity','line_value']).to_csv(OUT/'order_items.csv',index=False)
print(f'Generated {len(customers)} customers, {len(events)} events, {len(orders)} orders.')
