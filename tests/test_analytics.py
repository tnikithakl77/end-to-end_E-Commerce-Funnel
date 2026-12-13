import pandas as pd
from src.analytics import funnel_metrics, cohort_retention, customer_churn_table


def test_funnel_counts_and_conversion():
    e=pd.DataFrame({'session_id':['a','a','a','b','b','c'],'event_type':['product_view','add_to_cart','purchase','product_view','add_to_cart','product_view']})
    f=funnel_metrics(e)
    assert f.iloc[0].sessions == 3
    assert f.iloc[1].sessions == 2
    assert round(f.iloc[1].conversion_from_previous,2) == 66.67


def test_cohort_retention_base_month_is_one():
    o=pd.DataFrame({'customer_id':['a','a','b'],'order_date':pd.to_datetime(['2024-01-05','2024-02-01','2024-01-10']),'status':['completed']*3})
    c=cohort_retention(o)
    assert (c.iloc[:,0] == 1.0).all()


def test_churn_table_marks_never_purchased():
    c=pd.DataFrame({'customer_id':['a','b'],'signup_date':pd.to_datetime(['2024-01-01','2024-01-01']),'channel':['Email','Social'],'region':['East','West']})
    o=pd.DataFrame({'customer_id':['a'],'order_date':pd.to_datetime(['2024-12-01']),'status':['completed'],'order_id':['o1'],'order_value':[10]})
    out=customer_churn_table(c,o,observation_date='2025-04-01',inactivity_days=90)
    assert out.loc[out.customer_id=='b','churn_risk'].iloc[0] == 'Inactive'
