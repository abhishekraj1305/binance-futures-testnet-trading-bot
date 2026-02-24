import os
import streamlit as st
from dotenv import load_dotenv

from bot.logging_config import setup_logging
from bot.client import BinanceFuturesClient
from bot.validators import OrderParams, validate
from bot.orders import place_order

st.set_page_config(page_title="Trading Bot UI", page_icon="🤖", layout="centered")

load_dotenv()
logger = setup_logging("logs")

api_key = os.getenv("BINANCE_API_KEY")
api_secret = os.getenv("BINANCE_API_SECRET")
base_url = os.getenv("BINANCE_BASE_URL", "https://testnet.binancefuture.com")

st.title("🤖 Binance Futures Testnet Trading Bot")

if not api_key or not api_secret:
    st.error("Missing BINANCE_API_KEY / BINANCE_API_SECRET in .env")
    st.stop()

client = BinanceFuturesClient(api_key, api_secret, base_url, logger)

st.subheader("Place an Order")

symbol = st.text_input("Symbol", value="BTCUSDT").upper().strip()
side = st.selectbox("Side", ["BUY", "SELL"])
order_type = st.selectbox("Order Type", ["MARKET", "LIMIT", "STOP_MARKET"])

qty = st.number_input("Quantity", min_value=0.001, value=0.002, step=0.001, format="%.3f")

price = None
trigger = None

if order_type == "LIMIT":
    price = st.number_input("Limit Price", min_value=0.1, value=800000.0, step=0.1)

if order_type == "STOP_MARKET":
    trigger = st.number_input("Trigger Price", min_value=0.1, value=60000.0, step=0.1)

if st.button("Place Order"):
    try:
        params = OrderParams(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=float(qty),
            price=float(price) if price is not None else None,
            trigger_price=float(trigger) if trigger is not None else None,
        )
        validate(params)

        res = place_order(client, params)

        st.success("✅ Order placed successfully!")
        st.json(res)

    except Exception as e:
        st.error(f"❌ {e}")
