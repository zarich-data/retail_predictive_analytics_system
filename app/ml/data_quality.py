import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest

class DataQualityEngine:
    @staticmethod
    def detect_anomalies(sales_series: pd.Series, contamination=0.05) -> pd.Series:
        if len(sales_series) < 20:
            return pd.Series([False] * len(sales_series))
        model = IsolationForest(contamination=contamination, random_state=42)
        sales_2d = sales_series.values.reshape(-1, 1)
        predictions = model.fit_predict(sales_2d)
        return pd.Series(predictions == -1, index=sales_series.index)