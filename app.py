import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3
from pathlib import Path
from model import train,FEATURES
st.set_page_config(page_title='FlightSense IQ',page_icon='✈️',layout='wide')
st.markdown('''<style>.stApp{background:#081322;color:#e5efff} [data-testid=stSidebar]{background:#101f33} [data-testid=stMetric]{background:#14263e;border:1px solid #25415d;border-radius:15px;padding:20px} .hero{background:linear-gradient(110deg,#103b61,#12253e);padding:28px;border-radius:18px;border:1px solid #265c80;margin-bottom:20px} h1,h2,h3{color:#e5efff!important}</style><div class="hero"><small>FLIGHTSENSE IQ / AVIATION OPERATIONS • DAY 15</small><h1>Flight intelligence control centre</h1>Historical operations · Predictive analytics · Decision support</div>''',unsafe_allow_html=True)
@st.cache_data
def load():
    return pd.read_parquet('flights.parquet')
if not Path('flights.parquet').exists():
    st.error('Run ingest.py on the 2008 ASA flight dataset first. See README.');st.stop()
d=load(); st.sidebar.title('✈ FlightSense IQ'); page=st.sidebar.radio('WORKSPACE',['Overview','Airlines & airports','Delay causes','Prediction studio','SQL lab','Data explorer'])
months=st.sidebar.multiselect('Months',sorted(d.Month.unique()),default=sorted(d.Month.unique())); carriers=st.sidebar.multiselect('Airlines',sorted(d.UniqueCarrier.dropna().unique()))
f=d[d.Month.isin(months)]; f=f[f.UniqueCarrier.isin(carriers)] if carriers else f
v=f[(f.Cancelled==0)&(f.Diverted==0)&f.ArrDelay.notna()]
if f.empty: st.warning('No flights match filters');st.stop()
def chart(fig):
    fig.update_layout(template='plotly_dark',paper_bgcolor='#14263e',plot_bgcolor='#14263e',margin=dict(l=20,r=20,t=50,b=20),colorway=['#38bdf8','#22d3ee','#818cf8','#fbbf24']);st.plotly_chart(fig,use_container_width=True)
if page=='Overview':
    a,b,c,e=st.columns(4);a.metric('Scheduled flights',f'{len(f):,}');b.metric('Arrival delays ≥15 min',f'{v.ArrDelay.ge(15).mean():.1%}');c.metric('Cancelled',f'{f.Cancelled.mean():.1%}');e.metric('Mean arrival delay',f'{v.ArrDelay.mean():.1f} min')
    m=v.groupby('date').ArrDelay.mean().reset_index();chart(px.line(m,x='date',y='ArrDelay',title='Daily arrival delay trend'))
    a,b=st.columns(2)
    with a: chart(px.bar(f.UniqueCarrier.value_counts().rename_axis('Airline').reset_index(name='Flights'),x='Airline',y='Flights',title='Flights by airline'))
    with b: chart(px.bar(f.Origin.value_counts().head(15).rename_axis('Airport').reset_index(name='Flights'),x='Airport',y='Flights',title='Busiest departure airports'))
elif page=='Airlines & airports':
    for col in ['UniqueCarrier','Origin','Dest']:
        g=v.groupby(col).ArrDelay.agg(flights='size',mean_delay='mean',delay_rate=lambda x:x.ge(15).mean()).query('flights >= 100').nlargest(20,'delay_rate').reset_index();chart(px.bar(g,x=col,y='delay_rate',hover_data=['flights','mean_delay'],title=f'Delay rate by {col} (minimum 100 flights)'))
    routes=f.groupby(['Origin','Dest']).size().nlargest(20).reset_index(name='Flights');st.dataframe(routes)
elif page=='Delay causes':
    cols=['CarrierDelay','WeatherDelay','NASDelay','SecurityDelay','LateAircraftDelay']; g=f[cols].sum(min_count=1).rename_axis('Cause').reset_index(name='Reported minutes');chart(px.bar(g,x='Cause',y='Reported minutes',title='Reported delay causes'));st.caption('Missing cause values are not treated as observed zero delays.')
    chart(px.bar(f.groupby('Month').Cancelled.mean().reset_index(),x='Month',y='Cancelled',title='Monthly cancellation rate'))
elif page=='Prediction studio':
    st.caption('Historical model for completed, non-diverted flights. Uses only scheduled information; not a live flight forecast.')
    @st.cache_resource
    def fitted(): return train(load())
    if st.button('Train / load model'): st.session_state['trained']=True
    if st.session_state.get('trained'):
        p,metrics=fitted();st.json(metrics)
        r={}; cols=st.columns(3)
        for i,k in enumerate(FEATURES):
            with cols[i%3]:
                if k in ['UniqueCarrier','Origin','Dest']: r[k]=st.selectbox(k,sorted(d[k].dropna().unique()))
                elif k=='Month': r[k]=st.slider(k,1,12,6)
                elif k=='DayOfWeek': r[k]=st.slider(k,1,7,1)
                elif k=='CRSDepTime':
                    t=st.time_input('Scheduled departure');r[k]=t.hour*100+t.minute
                else:r[k]=st.number_input('Distance (miles)',min_value=1,value=500)
        prob=p.predict_proba(pd.DataFrame([r]))[0,1];st.metric('Estimated probability of arrival delay ≥15 min',f'{prob:.1%}')
elif page=='SQL lab':
    from queries import QUERIES
    name=st.selectbox('Business question',list(QUERIES));q=QUERIES[name];st.code(q,language='sql')
    if st.button('Execute query'):
        with sqlite3.connect(':memory:') as con:
            f.to_sql('flights',con,index=False);result=pd.read_sql_query(q,con)
        st.dataframe(result);st.download_button('Download result',result.to_csv(index=False),'query.csv')
else:
    st.dataframe(f.head(1000));st.download_button('Download filtered sample',f.head(10000).to_csv(index=False),'flights_sample.csv');st.caption('Preview limited to 1,000 rows; export limited to 10,000.')
