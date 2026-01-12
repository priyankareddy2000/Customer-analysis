from sqlalchemy import create_engine,text,inspect

import os
from pathlib import Path

import pandas as pd;

df = pd.read_excel(r"C:\Users\paekula\Downloads\customer_shopping_behavior.xlsx", engine="openpyxl")
#print(df.info())
#print(df.head())
#print(df.describe())
#print(df.isnull().sum())
df['Review Rating']=df.groupby('Category')['Review Rating'].transform(lambda x:x.fillna(x.median()))
print(df.isnull().sum())
df.columns=df.columns.str.lower()
df.columns=df.columns.str.replace(' ','_')
print(df.columns)

df = df.rename(columns={'purchase_amount_(usd)': 'Purchase_amount'})
print(df.columns)

#create a column age_group
labels=['Young Adult','Adult','Middle-aged','senior']
df['age_group']=pd.qcut(df['age'],q=4,labels=labels)
print(df[['age','age_group']].head(10))

#create a column purchase_frequency_days
frequency_mapping={
    'Fortnightly':14,
    'Weekly':7,
    'Monthly':30,
    'Quarterly':90,
    'Bi-weekly':14,
    'Annually':365,
    'Every 3 months':90
}
df['purchase_frequency_days']=df['frequency_of_purchases'].map(frequency_mapping)
print(df[['purchase_frequency_days','frequency_of_purchases']].head(10))
#both the columns are same so we are dropping promo_code column
print(df[['discount_applied','promo_code_used']].head(10))
#print(df['discount_applied']==df['promo_code_used']).all//It is showing as NoneType
df=df.drop('promo_code_used',axis=1)
print(df.columns)



#2) Build the SQLAlchemy engine URL ---
PG_USER = os.getenv("PG_USER", "postgres")
PG_PASS = os.getenv("PG_PASS", "admin123")        # <- change
PG_HOST = os.getenv("PG_HOST", "localhost")
PG_PORT = os.getenv("PG_PORT", "5432")
PG_DB   = os.getenv("PG_DB",  "customer_behaviour")  



engine = create_engine(f"postgresql+psycopg2://{"postgres"}:{"admin123"}@{"localhost"}:{5432}/{"customer_behaviour"}",
                       pool_pre_ping=True)

df_clean = df
df_clean.to_sql(
    "customer",   # <-- table name you'll see in pgAdmin
    con=engine,
    schema="public",
    if_exists="replace",                  # use "append" to add to an existing table
    index=False,
    chunksize=10_000
)

print(f"Wrote {len(df_clean)} rows to public.customer")
