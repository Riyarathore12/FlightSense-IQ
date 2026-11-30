import pandas as pd
import joblib
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score,roc_auc_score,balanced_accuracy_score
FEATURES=['Month','DayOfWeek','CRSDepTime','UniqueCarrier','Origin','Dest','Distance']
CAT=['UniqueCarrier','Origin','Dest']
def train(d):
    d=d.loc[(d.Cancelled==0)&(d.Diverted==0)].dropna(subset=FEATURES+['ArrDelay']).sort_values('date')
    cutoff=d.date.iloc[int(len(d)*.8)]
    a=d[d.date<cutoff]; b=d[d.date>=cutoff]
    if len(a)<20 or len(b)<20: raise ValueError('Need more dated flight records')
    a=a.sample(min(len(a),300000),random_state=42); b=b.sample(min(len(b),100000),random_state=42)
    y=a.ArrDelay.ge(15); t=b.ArrDelay.ge(15)
    p=make_pipeline(ColumnTransformer([('cat',OneHotEncoder(handle_unknown='ignore'),CAT)],remainder='passthrough'),LogisticRegression(max_iter=500,solver='liblinear'))
    # Scale numeric inputs for logistic regression.
    from sklearn.preprocessing import StandardScaler
    p=make_pipeline(ColumnTransformer([('cat',OneHotEncoder(handle_unknown='ignore'),CAT),('num',StandardScaler(),[x for x in FEATURES if x not in CAT])]),LogisticRegression(max_iter=500,solver='liblinear'))
    p.fit(a[FEATURES],y); pred=p.predict(b[FEATURES]); prob=p.predict_proba(b[FEATURES])[:,1]
    metrics={'Accuracy':accuracy_score(t,pred),'Balanced accuracy':balanced_accuracy_score(t,pred),'ROC AUC':roc_auc_score(t,prob),'Test rows':len(b),'Cutoff':str(cutoff.date())}
    return p,metrics
