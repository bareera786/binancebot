import os
import asyncio
import aiohttp
import hmac
import hashlib
import time
import json
import logging
import math
from urllib.parse import urlencode

class BinanceAPI:
    BASE_URL = "https://api.binance.com"
    TESTNET_URL = "https://testnet.binance.vision"
    WS_URL = "wss://stream.binance.com:9443/ws"
    WS_TEST_URL = "wss://testnet.binance.vision/ws"
    
    def __init__(self, config):
        self.config = config
        self.logger = logging.getLogger('exchange')
        self.session = None
        self.connected = False
        self.symbol_precision = {}
        
        # Determine base URLs
        self.base_url = self.TESTNET_URL if config.testnet else self.BASE_URL
        
        # API credentials
        self.api_key = config.binance_api_key
        self.api_secret = config.binance_api_secret
        
    async def initialize(self):
        """Initialize connection to Binance"""
        self.session = aiohttp.ClientSession()
        self.connected = True
        
        # Load precision for all target coins
        for symbol in self.config.target_coins:
            await self.load_symbol_precision(symbol)
            
        self.logger.info("Binance API initialized successfully")
        return True
        
    async def load_symbol_precision(self, symbol):
        """Load precision information for a symbol"""
        endpoint = "/api/v3/exchangeInfo"
        params = {'symbol': symbol}
        
        data = await self._public_request("GET", endpoint, params)
        if not data or 'symbols' not in data or len(data['symbols']) == 0:
            self.logger.error(f"Failed to load symbol info for {symbol}")
            return
            
        symbol_data = data['symbols'][0]
        
        # Extract quantity precision
        for filter in symbol_data['filters']:
            if filter['filterType'] == 'LOT_SIZE':
                step_size = float(filter['stepSize'])
                precision = self._calculate_precision(step_size)
                self.symbol_precision[symbol] = precision
                self.logger.info(f"Precision for {symbol}: {precision} decimal places")
                return
                
        # Fallback if LOT_SIZE not found
        self.symbol_precision[symbol] = 6
        self.logger.warning(f"Using default precision (6) for {symbol}")
    
    def _calculate_precision(self, step_size):
        """Calculate precision based on step size"""
        if step_size >= 1:
            return 0
        return int(round(-math.log10(step_size)))
    
    def format_quantity(self, symbol, quantity):
        """Format quantity according to symbol precision"""
        precision = self.symbol_precision.get(symbol, 6)
        return round(quantity, precision)
    
    async def _public_request(self, method, endpoint, params=None):
        """Send public request to Binance API"""
        url = f"{self.base_url}{endpoint}"
        try:
            async with self.session.request(method, url, params=params) as response:
                if response.status != 200:
                    error = await response.text()
                    self.logger.error(f"Public API error {response.status}: {error}")
                    return None
                return await response.json()
        except Exception as e:
            self.logger.error(f"Public request failed: {e}", exc_info=True)
            return None

    async def _signed_request(self, method, endpoint, params=None):
        """Send signed request to Binance API"""
        if params is None:
            params = {}
            
        params['timestamp'] = int(time.time() * 1000)
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode('utf-8'),
            query_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        
        params['signature'] = signature
        
        headers = {'X-MBX-APIKEY': self.api_key}
        
        url = f"{self.base_url}{endpoint}"
        
        try:
            async with self.session.request(
                method, url, params=params, headers=headers
            ) as response:
                if response.status != 200:
                    error = await response.text()
                    self.logger.error(f"Signed API error {response.status}: {error}")
                    return None
                    
                return await response.json()
        except Exception as e:
            self.logger.error(f"Signed request failed: {e}", exc_info=True)
            return None

    async def get_account_info(self):
        """Get current account information"""
        return await self._signed_request("GET", "/api/v3/account")
    
    async def get_balance(self, asset='USDT'):
        """Get specific asset balance"""
        account_info = await self.get_account_info()
        if not account_info:
            return 0.0
            
        for balance in account_info['balances']:
            if balance['asset'] == asset:
                return float(balance['free'])
        return 0.0

    async def get_historical_data(self, symbol, timeframe, limit=100):
        """Get historical candle data"""
        endpoint = "/api/v3/klines"
        params = {
            'symbol': symbol,
            'interval': timeframe,
            'limit': limit
        }
        
        data = await self._public_request("GET", endpoint, params)
        if not data:
            return []
            
        candles = []
        for kline in data:
            candles.append({
                'timestamp': int(kline[0]),
                'open': float(kline[1]),
                'high': float(kline[2]),
                'low': float(kline[3]),
                'close': float(kline[4]),
                'volume': float(kline[5]),
                'close_time': int(kline[6]),
                'quote_volume': float(kline[7]),
                'trades': int(kline[8]),
                'taker_buy_base': float(kline[9]),
                'taker_buy_quote': float(kline[10])
            })
        
        return candles

    async def place_order(self, symbol, side, quantity, order_type="MARKET", price=None):
        """Place an order with precision handling"""
        # Format quantity according to exchange rules
        formatted_qty = self.format_quantity(symbol, quantity)
        
        self.logger.debug(f"Order details: Symbol={symbol}, Side={side}, Qty={formatted_qty}")
        
        params = {
            'symbol': symbol,
            'side': side.upper(),
            'type': order_type.upper(),
            'quantity': formatted_qty
        }
        
        if price:
            params['price'] = price
            
        if order_type.upper() == 'LIMIT':
            params['timeInForce'] = 'GTC'
            
        result = await self._signed_request("POST", "/api/v3/order", params)
        
        if result:
            self.logger.info(f"Order executed: {result}")
        else:
            self.logger.error("Order failed")
            
        return result
    
    async def close(self):
        """Clean up resources"""
        if self.session:
            await self.session.close()
        self.connected = False
        self.logger.info("Binance connection closed")