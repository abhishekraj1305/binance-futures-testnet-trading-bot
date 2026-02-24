from dataclasses import dataclass

VALID_SIDES = {"BUY", "SELL"}
VALID_TYPES = {"MARKET", "LIMIT", "STOP_MARKET"}  # reliable on algo endpoint

@dataclass(frozen=True)
class OrderParams:
    symbol: str
    side: str
    order_type: str
    quantity: float
    price: float | None = None          # LIMIT
    trigger_price: float | None = None  # STOP_MARKET

def validate(params: OrderParams) -> None:
    if not params.symbol or not params.symbol.isalnum():
        raise ValueError("symbol must be alphanumeric (e.g., BTCUSDT).")

    side = params.side.upper()
    if side not in VALID_SIDES:
        raise ValueError("side must be BUY or SELL.")

    otype = params.order_type.upper()
    if otype not in VALID_TYPES:
        raise ValueError("order type must be MARKET, LIMIT, or STOP_MARKET.")

    if params.quantity <= 0:
        raise ValueError("quantity must be > 0.")

    if otype == "LIMIT":
        if params.price is None or params.price <= 0:
            raise ValueError("price (>0) is required for LIMIT orders.")

    if otype == "STOP_MARKET":
        if params.trigger_price is None or params.trigger_price <= 0:
            raise ValueError("trigger_price (>0) is required for STOP_MARKET.")