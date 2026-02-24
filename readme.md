@"
# Binance Futures Testnet Trading Bot (CLI)

## What this does
A simplified CLI trading bot that places MARKET and LIMIT orders on Binance USDT-M Futures Testnet.
Includes input validation and logging for each API request/response.

## Setup
1. Create Binance Futures Testnet account and generate API key/secret at:
   https://testnet.binancefuture.com
2. Create a `.env` file in the project root:

BINANCE_API_KEY=YOUR_KEY
BINANCE_API_SECRET=YOUR_SECRET
BINANCE_BASE_URL=https://testnet.binancefuture.com

> Do not commit `.env`.

## Install
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt