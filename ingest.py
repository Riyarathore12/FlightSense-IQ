import pandas as pd
from pathlib import Path
URL='https://raw.githubusercontent.com/mwaskom/seaborn-data/master/flights.csv'
# Use the public US DOT-derived 2008 flight records distributed by ASA.
URL='https://stat-computing.org/dataexpo/2009/2008.csv.bz2'
def ingest(path):
    cols=['Year','Month','DayofMonth','DayOfWeek','CRSDepTime','UniqueCarrier','Origin','Dest','Distance','ArrDelay','Cancelled','Diverted','DepDelay','CarrierDelay','WeatherDelay','NASDelay','SecurityDelay','LateAircraftDelay']
    chunks=[]
    for c in pd.read_csv(path,usecols=cols,chunksize=200000,encoding='latin1'):
        chunks.append(c)
    d=pd.concat(chunks,ignore_index=True)
    d['date']=pd.to_datetime(dict(year=d.Year,month=d.Month,day=d.DayofMonth))
    d.to_parquet('flights.parquet',index=False)
    print('Records:',len(d))
if __name__=='__main__':
    import sys
    ingest(sys.argv[1])
