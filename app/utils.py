import joblib
import os
import pandas as pd
from flask import current_app

def load_model(model_name):
    model_path = os.path.join(current_app.root_path, '..', f'{model_name}')
    return joblib.load(model_path)

def predict_with_model(model, data):
    return model.predict(data)

def save_report(df, teacher_id):
    reports_dir = os.path.join(current_app.root_path, '..', 'reports')
    os.makedirs(reports_dir, exist_ok=True)
    file_path = os.path.join(reports_dir, f'report_teacher_{teacher_id}.csv')
    df.to_csv(file_path, index=False)
    return file_path 