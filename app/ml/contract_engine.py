from decimal import Decimal
from typing import Dict

class ContractEngine:
    @staticmethod
    def generate_subscription(
        product_name: str,
        forecasted_monthly_qty: float,
        current_unit_price: Decimal,
        buffer_percent: float = 0.10,
        discount_percent: float = 0.05,
        overage_multiplier: float = 1.20
    ) -> Dict:
        guaranteed_qty = forecasted_monthly_qty * (1 + buffer_percent)
        fixed_price = guaranteed_qty * float(current_unit_price) * (1 - discount_percent)
        overage_price = float(current_unit_price) * overage_multiplier
        return {
            "product": product_name,
            "guaranteed_monthly_units": int(round(guaranteed_qty)),
            "fixed_monthly_price_ghs": round(fixed_price, 2),
            "overage_unit_price_ghs": round(overage_price, 2),
            "currency": "GHS",
            "contract_duration_months": 3,
            "auto_renew": True
        }