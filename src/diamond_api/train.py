"""Builds the pipeline, compares it with baselines, saves the model and metadata."""
import sklearn, json, joblib
from datetime import datetime, timezone
import pandas as pd 
import numpy as np
from sklearn.impute import KNNImputer
from sklearn.preprocessing import OneHotEncoder, PolynomialFeatures, StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression
from sklearn.compose import TransformedTargetRegressor
from sklearn.metrics import mean_squared_error, mean_absolute_error


def prepare(df):
    df=df.drop_duplicates()
    # Treat outliers. Outliers can hurt model predictions, so detect and handle them.
    df.loc[df['y']==31.80,['y','z']]=[5.12, 3.18]
    df.loc[df['y']==58.90,['y','z']]=[8.06, 4.76]
    df.loc[df['z']==31.80,['z']]=[3.18]
    return df

def split(df):
    y=df['price']
    x=df.drop(columns='price')
    X_train, X_test, y_train, y_test = train_test_split(
        x, y, test_size=0.2, random_state=42)    
    return X_train, X_test, y_train, y_test

def buid_pipe():
    preprocessor = ColumnTransformer([
    ("num", Pipeline([("impute", KNNImputer(n_neighbors=2)),
                      ("poly", PolynomialFeatures(degree=2, include_bias=False)), 
                      ("scaler", StandardScaler())]), ["carat","depth","table","x","y","z"]),
    ("cat", OneHotEncoder(handle_unknown="ignore"), ["cut","color","clarity"]),
    ])
    full_pipe = Pipeline([("pre", preprocessor), ("model", HistGradientBoostingRegressor())])
    return full_pipe

def predict(X_train, X_test, y_train, y_test, pipe):
    results=[]
    bm1=DummyRegressor(strategy="median").fit(X_train[["carat"]], y_train)
    bm2=LinearRegression().fit(X_train[["carat"]], y_train)
    pipe=pipe.fit(X_train, y_train)
    pipe_trans=TransformedTargetRegressor(regressor=pipe, func=np.log1p, inverse_func=np.expm1).fit(X_train, y_train)
    
    for name,m in [['DR',bm1],['LR',bm2],['Pipeline', pipe], ['Pipeline with TTR', pipe_trans]]:        
        if name in ['DR', 'LR']:
            pred=m.predict(X_test[["carat"]])
        else:
            pred=m.predict(X_test)
        MAE= round(mean_absolute_error(y_test, pred), 4)
        RMSE= round((mean_squared_error(y_test, pred) ** 0.5), 4)
        row=[name, MAE, RMSE]
        results.append(row)
    return results

def export(pipe,results, x_train):
    model_path='models/diamond_pipeline.joblib'
    meta_path='models/diamond_pipeline_metadata.json'
    
    model_card = {
        'model_version': f"{type(pipe.named_steps['model']).__name__}_v1",
        'sklearn_version': sklearn.__version__,
        'trained_at' : datetime.now().isoformat(),
        'features': list(pipe.feature_names_in_),
        'metrics': results[-2],
        'trsined_with' : f'{len(x_train)} rows',
        'allowed_cat_values' : {'cut':['Fair', 'Good', 'Very' 'Good', 'Premium', 'Ideal'],
                                'color':[ 'D', 'E', 'F', 'G', 'H', 'I', 'J'],
                                'clarity': ['I1', 'SI2', 'SI1', 'VS2', 'VS1', 'VVS2', 'VVS1', 'IF']}
    }

    joblib.dump(pipe, model_path)
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(model_card, f, indent=2)
    return model_card



def train():
    df=pd.read_csv('data/raw/diamonds.csv')
    df=prepare(df)    
    print('Dataset successfully loaded and prepared for splitting...')

    X_train, X_test, y_train, y_test = split(df)
    print('Dataset successfully splitted into train and test sets...')
    X_test.to_csv('data/processed/x_test.csv')

    pipe=buid_pipe()
    print('Built pipeline successfully...')

    results=predict(X_train, X_test, y_train, y_test, pipe)
    print('trained and predicted pipeline successfully...')
    table=pd.DataFrame(results, columns=['MODEL', 'MAE', 'RMSE'], index=None)
    print(table.head())

    model_card=export(pipe,results, X_train)
    print(json.dumps(model_card, indent=4))
    print('Eported pipeline and metadata successfully...')


if __name__=='__main__':
    train()