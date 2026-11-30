QUERIES={}
for label,col in [('Airline','UniqueCarrier'),('Origin','Origin'),('Destination','Dest'),('Month','Month'),('Weekday','DayOfWeek')]:
    for metric,expr,where in [('Flight count','COUNT(*)','1=1'),('Cancellation rate','AVG(Cancelled)','1=1'),('Mean arrival delay','AVG(ArrDelay)','Cancelled=0 AND Diverted=0 AND ArrDelay IS NOT NULL'),('Late arrival rate','AVG(CASE WHEN ArrDelay>=15 THEN 1.0 ELSE 0.0 END)','Cancelled=0 AND Diverted=0 AND ArrDelay IS NOT NULL'),('Mean distance','AVG(Distance)','Distance IS NOT NULL')]:
        QUERIES[f'{label}: {metric}']=f'SELECT {col}, {expr} AS metric, COUNT(*) AS observations FROM flights WHERE {where} GROUP BY {col} ORDER BY metric DESC LIMIT 50'
