class DynamicPricingEngine:
    BASE_PRICE: float
    ALPHA: float
    @classmethod
    def get_current_unit_price(cls) -> float: ...
    @classmethod
    def get_market_report(cls) -> dict: ...
