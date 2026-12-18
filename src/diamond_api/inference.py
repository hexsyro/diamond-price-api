"""Shared prediction function used by the API, scripts and tests."""
import pandas as pd
import joblib



def predict_records(pipe, records):
    df=pd.DataFrame([r.model_dump() for r in records])
    preds=pipe.predict(df)
    return [round(float(p), 2) for p in preds]


if __name__=='__main__':
    records=[        
    {'carat':1.29,'cut':"Premium",'color':"F",'clarity':"VS1",'depth':60.9, 'table':58.0,'x':6.97,'y':7.01,'z':4.26},
    {'carat':1.51,'cut':"Good",'color':"I",'clarity':"VVS1",'depth':64.0, 'table':60.0,'x':7.21,'y':7.26,'z':4.63},
    {'carat':0.32,'cut':"Ideal",'color':"D",'clarity':"VS2",'depth':62.2, 'table':56.0,'x':4.4,'y':4.38,'z':2.73},]
    pipe=joblib.load('models/model.joblib')
    result=predict_records(pipe, records)
    print(result)