import hmac
import hashlib
import time
from urllib.parse import urlencode

import requests


class BinanceFuturesClient:
    def __init__(self, api_key: str, api_secret: str, base_url: str, logger):
        self.api_key = api_key
        self.api_secret = api_secret.encode("utf-8")
        self.base_url = base_url.rstrip("/")
        self.logger = logger
        self.session = requests.Session()
        self.session.headers.update({"X-MBX-APIKEY": self.api_key})

    def _sign(self, params: dict) -> str:
        query = urlencode(params)
        signature = hmac.new(
            self.api_secret,
            query.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()
        return query + f"&signature={signature}"

    def _request(self, method: str, path: str, params: dict | None = None, signed: bool = False):
        params = params or {}
        url = f"{self.base_url}{path}"

        if signed:
            params["timestamp"] = int(time.time() * 1000)
            params.setdefault("recvWindow", 5000)
            query = self._sign(params)
        else:
            query = urlencode(params)

        full_url = url + (f"?{query}" if query else "")

        self.logger.info(f"API REQUEST | {method} {full_url}")

        try:
            response = self.session.request(method, full_url, timeout=20)
            self.logger.info(f"API RESPONSE | {response.status_code} | {response.text}")

            if response.status_code >= 400:
                raise RuntimeError(f"Binance API error {response.status_code}: {response.text}")

            return response.json()

        except requests.exceptions.RequestException as e:
            self.logger.exception(f"Network error: {e}")
            raise
