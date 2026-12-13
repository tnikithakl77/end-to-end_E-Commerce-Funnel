import streamlit as st
import pandas as pd
import plotly.express as px
import runpy
from src.data_loader import load_data
from src.analytics import funnel_metrics, rfm_table, cohort_retention, customer_churn_table

st.set_page_config(page_title='ShopPulse | E-commerce Analytics', page_icon='🛍️', layout='wide')
st.markdown("""
<style>
[data-testid="stAppViewContainer"] {background: linear-gradient(135deg,#0b1220 0%,#111827 65%,#14263b 100%); color:#f8fafc}
[data-testid="stSidebar"] {background:#101a2b}
.metric-card {background:#172338;border:1px solid #263954;border-radius:14px;padding:18px}
h1,h2,h3 {color:#f8fafc}
</style>
""",unsafe_allow_html=True)
st.title('🛍️ ShopPulse Analytics')
st.caption('E-commerce funnel • Customer value • Retention • Churn | Synthetic portfolio dataset')
try:
    customers, events, orders, items = load_data()
except FileNotFoundError:
    # Streamlit Community Cloud starts from a clean checkout; create demo data on first run.
    runpy.run_path('scripts/generate_data.py')
    customers, events, orders, items = load_data()

date_min, date_max = events.event_time.min().date(), events.event_time.max().date()
with st.sidebar:
    st.header('Dashboard filters')
    start = st.date_input('From', value=date_min, min_value=date_min, max_value=date_max)
    end = st.date_input('To', value=date_max, min_value=date_min, max_value=date_max)
    channels = st.multiselect('Acquisition channel', sorted(customers.channel.unique()), default=sorted(customers.channel.unique()))
    inactivity = st.slider('Churn inactivity threshold (days)',60,180,90,step=15)
if start > end:
    st.error('Start date must be before end date.'); st.stop()
cust_f = customers[customers.channel.isin(channels)]
ev_f = events[(events.event_time.dt.date >= start) & (events.event_time.dt.date <= end) & events.customer_id.isin(cust_f.customer_id)]
ord_f = orders[(orders.order_date.dt.date >= start) & (orders.order_date.dt.date <= end) & orders.customer_id.isin(cust_f.customer_id)]
paid = ord_f[ord_f.status.eq('completed')]
funnel = funnel_metrics(ev_f)
rfm = rfm_table(cust_f, ord_f, observation_date=pd.Timestamp(end)+pd.Timedelta(days=1))
churn = customer_churn_table(cust_f, ord_f, observation_date=pd.Timestamp(end)+pd.Timedelta(days=1), inactivity_days=inactivity)
revenue = paid.order_value.sum()
buyers = paid.customer_id.nunique()
repeat = int((paid.groupby('customer_id').order_id.nunique()>1).sum())
views = int(funnel.iloc[0].sessions) if len(funnel) else 0
purchases = int(funnel.iloc[-1].sessions) if len(funnel) else 0
cols=st.columns(5)
for col,label,value in zip(cols,['Revenue','Completed orders','Unique buyers','View→Purchase','Repeat buyers'],[f'₹{revenue:,.0f}',f'{len(paid):,}',f'{buyers:,}',f'{purchases/views*100:.1f}%' if views else '0%',f'{repeat:,}']):
    col.metric(label,value)
st.divider()
left,right=st.columns(2)
with left:
    st.subheader('Conversion funnel')
    st.plotly_chart(px.funnel(funnel,x='sessions',y='stage',color='stage',title='Unique sessions by stage'),use_container_width=True)
    st.dataframe(funnel,hide_index=True,use_container_width=True)
with right:
    st.subheader('Customer segments (RFM)')
    if not rfm.empty:
        seg=rfm.segment.value_counts().rename_axis('segment').reset_index(name='customers')
        st.plotly_chart(px.bar(seg,x='segment',y='customers',color='segment'),use_container_width=True)
        st.dataframe(rfm[['customer_id','recency_days','frequency','monetary','R','F','M','segment']],hide_index=True,use_container_width=True)
    else: st.info('No completed orders in the selected period.')
st.divider()
left,right=st.columns(2)
with left:
    st.subheader('Cohort retention')
    retention=cohort_retention(ord_f)
    if not retention.empty:
        heat=retention.copy(); heat.index=heat.index.astype(str)
        st.plotly_chart(px.imshow(heat,labels=dict(x='Months since first purchase',y='Cohort month',color='Retention'),color_continuous_scale='Blues',aspect='auto',title='Retention by first-purchase cohort'),use_container_width=True)
    else: st.info('No cohort data for this date range.')
with right:
    st.subheader('Churn / inactivity status')
    st.caption(f'Inactive = no completed purchase in {inactivity}+ days; heuristic, not a trained prediction.')
    status=churn.churn_risk.value_counts().rename_axis('status').reset_index(name='customers')
    st.plotly_chart(px.pie(status,names='status',values='customers',hole=.45),use_container_width=True)
    st.dataframe(churn[['customer_id','channel','region','recency_days','orders_count','total_spend','churn_risk']],hide_index=True,use_container_width=True)
st.divider()
st.subheader('Revenue by acquisition channel')
if not paid.empty:
    by_channel=paid.merge(cust_f[['customer_id','channel']],on='customer_id',how='left').groupby('channel',as_index=False).agg(revenue=('order_value','sum'),orders=('order_id','nunique'),buyers=('customer_id','nunique'))
    st.plotly_chart(px.bar(by_channel,x='channel',y='revenue',color='channel',hover_data=['orders','buyers']),use_container_width=True)
st.download_button('Download filtered orders CSV',ord_f.to_csv(index=False).encode(),file_name='filtered_orders.csv',mime='text/csv')
st.caption('Portfolio demo data is synthetic and seeded. Business metrics are illustrative; churn is an inactivity heuristic.')
