def format_currency(amount: float, currency: str = "GHS") -> str:
    return f"{currency} {amount:,.2f}"

def get_region_from_city(city: str) -> str:
    mapping = {
        "Accra": "Greater Accra",
        "Kumasi": "Ashanti",
        "Tamale": "Northern",
        "Takoradi": "Western",
        "Cape Coast": "Central"
    }
    return mapping.get(city, "Unknown")