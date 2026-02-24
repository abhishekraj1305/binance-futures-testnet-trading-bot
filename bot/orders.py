from bot.validators import OrderParams

def place_order(client, params: OrderParams) -> dict:
    otype = params.order_type.upper()

    if otype == "MARKET":
        payload = {
            "symbol": params.symbol.upper(),
            "side": params.side.upper(),
            "type": "MARKET",
            "quantity": params.quantity,
        }
        return client._request("POST", "/fapi/v1/order", params=payload, signed=True)

    if otype == "LIMIT":
        payload = {
            "symbol": params.symbol.upper(),
            "side": params.side.upper(),
            "type": "LIMIT",
            "quantity": params.quantity,
            "price": params.price,
            "timeInForce": "GTC",
        }
        return client._request("POST", "/fapi/v1/order", params=payload, signed=True)

    if otype == "STOP_MARKET":
        # Binance migrated conditional orders to Algo Order API (-4120 on /order). :contentReference[oaicite:2]{index=2}
        payload = {
            "symbol": params.symbol.upper(),
            "side": params.side.upper(),
            "type": "STOP_MARKET",
            "quantity": params.quantity,
            "triggerPrice": params.trigger_price,  # NOTE: triggerPrice (algo api)
            "algoType": "CONDITIONAL",
        }
        return client._request("POST", "/fapi/v1/algoOrder", params=payload, signed=True)

    raise ValueError(f"Unsupported order type: {otype}")