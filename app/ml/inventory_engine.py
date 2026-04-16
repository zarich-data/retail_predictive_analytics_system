import numpy as np
from math import sqrt
from scipy import stats

class InventoryEngine:
    @staticmethod
    def safety_stock(z_score: float, std_demand: float, lead_time_days: int) -> float:
        return z_score * std_demand * sqrt(lead_time_days)

    @staticmethod
    def reorder_point(avg_daily_demand: float, lead_time_days: int, safety_stock: float) -> float:
        return (avg_daily_demand * lead_time_days) + safety_stock

    @staticmethod
    def eoq(annual_demand: float, order_cost: float, holding_cost_per_unit: float) -> float:
        if holding_cost_per_unit <= 0:
            return annual_demand
        return sqrt((2 * annual_demand * order_cost) / holding_cost_per_unit)

    @staticmethod
    def z_score_for_service_level(service_level: float) -> float:
        """95% -> 1.645, 99% -> 2.326"""
        return stats.norm.ppf(service_level)