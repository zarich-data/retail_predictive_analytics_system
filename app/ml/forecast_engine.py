"""
Time‑series forecasting using Holt‑Winters Exponential Smoothing.
No Stan, no C++ compilation – works reliably in Docker.
"""
import pandas as pd
import numpy as np
from statsmodels.tsa.holtwinters import ExponentialSmoothing
import logging

logger = logging.getLogger(__name__)

class ForecastEngine:
    def __init__(self, seasonal_periods=7, trend='add', seasonal='add'):
        """
        seasonal_periods: 7 for weekly seasonality.
        For daily retail data, 7 is sufficient.
        """
        self.model = None
        self.seasonal_periods = seasonal_periods
        self.trend = trend
        self.seasonal = seasonal

    def train(self, df: pd.DataFrame) -> None:
        """
        df must have columns: 'ds' (datetime) and 'y' (float).
        """
        if len(df) < 14:
            raise ValueError("Need at least 14 days of data")
        # Sort and set index
        df = df.sort_values('ds')
        ts = df.set_index('ds')['y'].asfreq('D')
        # Interpolate missing days
        ts = ts.interpolate(method='linear').fillna(method='bfill').fillna(method='ffill')
        
        # Fit Holt‑Winters model
        self.model = ExponentialSmoothing(
            ts,
            trend=self.trend,
            seasonal=self.seasonal,
            seasonal_periods=self.seasonal_periods,
            initialization_method='estimated'
        ).fit()
        logger.info(f"Holt‑Winters model trained on {len(ts)} days")

    def forecast(self, df: pd.DataFrame, periods: int = 30) -> pd.DataFrame:
        """
        Returns DataFrame with columns: ds, yhat, yhat_lower, yhat_upper.
        Lower/upper are approximated by residual standard deviation.
        """
        if self.model is None:
            self.train(df)
        # Forecast
        forecast = self.model.forecast(periods)
        # Compute prediction intervals using residual variance
        residuals = self.model.resid.dropna()
        sigma = np.std(residuals) if len(residuals) > 0 else forecast.std() * 0.1
        z = 1.28  # 80% confidence interval
        lower = forecast - z * sigma
        upper = forecast + z * sigma
        
        # Create result dataframe
        last_date = df['ds'].max()
        future_dates = pd.date_range(start=last_date + pd.Timedelta(days=1), periods=periods, freq='D')
        
        result = pd.DataFrame({
            'ds': future_dates,
            'yhat': forecast.values,
            'yhat_lower': lower.values,
            'yhat_upper': upper.values
        })
        return result