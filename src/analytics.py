import pandas as pd
import numpy as np

FUNNEL_ORDER = ['product_view', 'add_to_cart', 'checkout_started', 'purchase']


def funnel_metrics(events):
    """Unique sessions at each stage; stage conversion relative to previous stage."""
    counts = events[events.event_type.isin(FUNNEL_ORDER)].groupby('event_type')['session_id'].nunique()
    rows, previous = [], None
    for stage in FUNNEL_ORDER:
        count = int(counts.get(stage, 0))
        rows.append({'stage': stage.replace('_', ' ').title(), 'sessions': count,
                     'conversion_from_previous': (count / previous * 100) if previous else 100.0,
                     'drop_off_from_previous': ((previous - count) / previous * 100) if previous else 0.0})
        previous = count
    return pd.DataFrame(rows)


def rfm_table(customers, orders, observation_date=None):
    if observation_date is None:
        observation_date = orders.order_date.max() + pd.Timedelta(days=1)
    paid = orders[orders.status.eq('completed')].copy()
    if paid.empty:
        return pd.DataFrame(columns=['customer_id','recency_days','frequency','monetary','R','F','M','segment'])
    rfm = paid.groupby('customer_id').agg(last_purchase=('order_date','max'), frequency=('order_id','nunique'), monetary=('order_value','sum')).reset_index()
    rfm['recency_days'] = (pd.Timestamp(observation_date) - rfm.last_purchase).dt.days
    # Quintile scores with rank-based bins robust to repeated values/small samples.
    rfm['R'] = pd.qcut(rfm.recency_days.rank(method='first', ascending=False), 5, labels=[1,2,3,4,5]).astype(int)
    rfm['F'] = pd.qcut(rfm.frequency.rank(method='first'), 5, labels=[1,2,3,4,5]).astype(int)
    rfm['M'] = pd.qcut(rfm.monetary.rank(method='first'), 5, labels=[1,2,3,4,5]).astype(int)
    def segment(row):
        if row.R >= 4 and row.F >= 4 and row.M >= 4: return 'Champions'
        if row.R >= 3 and row.F >= 4: return 'Loyal Customers'
        if row.R >= 4 and row.F <= 2: return 'New / Promising'
        if row.R <= 2 and row.F >= 3: return 'At Risk'
        if row.R <= 2 and row.F <= 2: return 'Hibernating'
        return 'Potential Loyalists'
    rfm['segment'] = rfm.apply(segment, axis=1)
    return rfm.merge(customers[['customer_id','channel','region']], on='customer_id', how='left')


def cohort_retention(orders):
    paid = orders[orders.status.eq('completed')][['customer_id','order_date']].copy()
    if paid.empty: return pd.DataFrame()
    paid['order_month'] = paid.order_date.dt.to_period('M')
    first = paid.groupby('customer_id').order_month.min().rename('cohort_month')
    paid = paid.join(first, on='customer_id')
    paid['cohort_age'] = (paid.order_month - paid.cohort_month).apply(lambda x: x.n)
    counts = paid.groupby(['cohort_month','cohort_age']).customer_id.nunique().unstack(fill_value=0)
    return counts.div(counts.iloc[:, 0], axis=0).round(3)


def customer_churn_table(customers, orders, observation_date=None, inactivity_days=90):
    if observation_date is None:
        observation_date = orders.order_date.max() + pd.Timedelta(days=1)
    completed = orders[orders.status.eq('completed')]
    agg = completed.groupby('customer_id').agg(last_purchase=('order_date','max'), orders_count=('order_id','nunique'), total_spend=('order_value','sum')).reset_index()
    out = customers.merge(agg, on='customer_id', how='left')
    out['recency_days'] = (pd.Timestamp(observation_date) - out.last_purchase).dt.days
    out['orders_count'] = out.orders_count.fillna(0).astype(int)
    out['total_spend'] = out.total_spend.fillna(0)
    out['churn_risk'] = np.where(out.last_purchase.isna() | (out.recency_days >= inactivity_days), 'Inactive',
                         np.where(out.recency_days >= inactivity_days * .7, 'At Risk', 'Active'))
    return out
