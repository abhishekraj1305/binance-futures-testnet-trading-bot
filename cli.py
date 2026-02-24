import argparse
import os
import sys

from dotenv import load_dotenv

from bot.logging_config import setup_logging
from bot.client import BinanceFuturesClient
from bot.validators import OrderParams, validate
from bot.orders import place_order


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Binance Futures Testnet Trading Bot (CLI)")

    # interactive mode
    p.add_argument("--interactive", action="store_true", help="Run in interactive menu mode")

    # standard CLI args
    p.add_argument("--symbol", help="e.g., BTCUSDT")
    p.add_argument("--side", choices=["BUY", "SELL"], help="BUY or SELL")
    p.add_argument("--type", choices=["MARKET", "LIMIT", "STOP_MARKET"], help="MARKET / LIMIT / STOP_MARKET")
    p.add_argument("--qty", type=float, help="Order quantity")

    # LIMIT params
    p.add_argument("--price", type=float, help="Required for LIMIT orders")

    # STOP_MARKET params (Algo order)
    p.add_argument("--trigger", type=float, help="Required for STOP_MARKET (trigger price)")

    return p


def prompt(msg: str, cast=str):
    while True:
        val = input(msg).strip()
        if not val:
            print("❌ Value cannot be empty.")
            continue
        try:
            return cast(val)
        except Exception:
            print("❌ Invalid value format. Try again.")


def interactive_inputs() -> OrderParams:
    print("\n=== Interactive Mode ===")
    symbol = prompt("Symbol (e.g., BTCUSDT): ", str).upper()
    side = prompt("Side (BUY/SELL): ", str).upper()

    print("Order Type Options: MARKET, LIMIT, STOP_MARKET")
    order_type = prompt("Order type: ", str).upper()

    qty = prompt("Quantity (e.g., 0.002): ", float)

    price = None
    trigger_price = None

    if order_type == "LIMIT":
        price = prompt("Limit Price: ", float)

    if order_type == "STOP_MARKET":
        trigger_price = prompt("Trigger Price: ", float)

    return OrderParams(
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=qty,
        price=price,
        trigger_price=trigger_price,
    )


def cli_inputs(args) -> OrderParams:
    missing = [k for k in ["symbol", "side", "type", "qty"] if getattr(args, k) in (None, "")]
    if missing:
        raise ValueError(f"Missing required args: {', '.join(missing)}. Use --interactive or provide all CLI args.")

    return OrderParams(
        symbol=args.symbol,
        side=args.side,
        order_type=args.type,
        quantity=args.qty,
        price=args.price,
        trigger_price=args.trigger,
    )


def main():
    load_dotenv()
    logger = setup_logging("logs")

    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")
    base_url = os.getenv("BINANCE_BASE_URL", "https://testnet.binancefuture.com")

    if not api_key or not api_secret:
        print("❌ Missing BINANCE_API_KEY / BINANCE_API_SECRET in .env")
        sys.exit(1)

    args = build_parser().parse_args()

    try:
        params = interactive_inputs() if args.interactive else cli_inputs(args)

        print("\n=== ORDER REQUEST SUMMARY ===")
        print(f"Symbol   : {params.symbol.upper()}")
        print(f"Side     : {params.side.upper()}")
        print(f"Type     : {params.order_type.upper()}")
        print(f"Quantity : {params.quantity}")

        if params.order_type.upper() == "LIMIT":
            print(f"Price    : {params.price}")

        if params.order_type.upper() == "STOP_MARKET":
            print(f"Trigger  : {params.trigger_price}")

        validate(params)

        client = BinanceFuturesClient(api_key, api_secret, base_url, logger)
        res = place_order(client, params)

        print("\n=== ORDER RESPONSE ===")
        # Algo order response fields can differ; still print safely
        for key in ["orderId", "algoId", "status", "executedQty", "avgPrice", "type", "side", "symbol"]:
            if key in res:
                print(f"{key:10}: {res.get(key)}")

        print("\n✅ SUCCESS: Order placed on testnet.")

    except Exception as e:
        logger.exception(f"Order failed: {e}")
        print("\n❌ FAILURE:", str(e))
        print("Tip: If you want guided prompts, run with --interactive")


if __name__ == "__main__":
    main()