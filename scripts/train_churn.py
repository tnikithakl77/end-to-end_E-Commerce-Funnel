"""Optional baseline churn classifier using synthetic inactivity labels.
For real prediction, define a future-window label and train only on prior-window features.
"""
from pathlib import Path
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, roc_auc_score
from sklearn.model_selection import train_test_split
from src.data_loader import load_data
from src.analytics import customer_churn_table

customers, events, orders, items = load_data()
base = customer_churn_table(customers, orders)
base['label'] = (base.churn_risk == 'Inactive').astype(int)
features = ['channel','region','orders_count','total_spend','recency_days']
X, y = base[features], base.label
if y.nunique() < 2 or len(base) < 30:
    print('Not enough class variation/data for a meaningful model. Generate a larger dataset or revise labels.')
else:
    categorical=['channel','region']; numeric=['orders_count','total_spend','recency_days']
    prep=ColumnTransformer([('cat',OneHotEncoder(handle_unknown='ignore'),categorical),('num',Pipeline([('impute',SimpleImputer(strategy='median')),('scale',StandardScaler())]),numeric)])
    model=Pipeline([('prep',prep),('clf',LogisticRegression(max_iter=1000,class_weight='balanced'))])
    Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.25,random_state=42,stratify=y)
    model.fit(Xtr,ytr); pred=model.predict(Xte); prob=model.predict_proba(Xte)[:,1]
    print(classification_report(yte,pred)); print('ROC-AUC:',round(roc_auc_score(yte,prob),3))
    print('Note: label and features use the same observation window; this is a demonstration, not a production forecast.')
