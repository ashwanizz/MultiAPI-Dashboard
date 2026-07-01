"""
Cryptocurrency module for MultiAPI Dashboard.

Integrates with the CoinGecko API (no API key required) to fetch
real-time cryptocurrency prices, market data, and rankings.
"""

from typing import Any, Dict, List, Optional

from api_client import APIClient, APIError
from config import Colors, CRYPTO_COIN_URL, CRYPTO_COINS_LIST_URL
from logger import logger
from utils import (
    Spinner,
    colorize,
    error,
    format_currency,
    format_large_number,
    format_number,
    format_percentage,
    highlight,
    info,
    print_key_value,
    print_separator,
    print_subheader,
    success,
    warning,
)


class CryptoService:
    """
    Service for fetching and displaying cryptocurrency data.

    Uses the CoinGecko public API which provides free access
    to cryptocurrency market data without an API key.
    """

    def __init__(self, client: APIClient) -> None:
        """
        Initialize the CryptoService.

        Args:
            client: Shared APIClient instance.
        """
        self.client = client
        self._coins_list: Optional[List[Dict[str, str]]] = None

    def get_crypto(self, name: str) -> Optional[Dict[str, Any]]:
        """
        Fetch cryptocurrency data by name or symbol.

        Resolves the user's input to a CoinGecko coin ID, then
        fetches detailed market data.

        Args:
            name: Cryptocurrency name or symbol (e.g., "bitcoin", "btc").

        Returns:
            Dictionary with parsed crypto data, or None on error.
        """
        try:
            # Resolve name to CoinGecko ID
            coin_id = self._resolve_coin_id(name)
            if not coin_id:
                print(f"\n  {error('⚠ Cryptocurrency not found.')}")
                print(
                    f"  {info('💡 Try: bitcoin, ethereum, solana, dogecoin, cardano')}"
                )
                return None

            # Fetch detailed coin data
            url = CRYPTO_COIN_URL.format(coin_id=coin_id)

            with Spinner(f"Fetching data for {coin_id}"):
                raw_data = self.client.get(
                    url,
                    params={
                        "localization": "false",
                        "tickers": "false",
                        "community_data": "false",
                        "developer_data": "false",
                        "sparkline": "false",
                    },
                    use_cache=True,
                )

            crypto = self._parse_response(raw_data)
            logger.info(f"Crypto data retrieved for: {coin_id}")
            return crypto

        except APIError as e:
            print(f"\n  {error(f'⚠ {e.message}')}")
            logger.error(f"Crypto fetch failed for {name}: {e.message}")
            return None

        except Exception as e:
            print(f"\n  {error('⚠ An unexpected error occurred.')}")
            logger.error(f"Unexpected crypto error for {name}: {e}")
            return None

    def _resolve_coin_id(self, name: str) -> Optional[str]:
        """
        Resolve a user-provided name/symbol to a CoinGecko coin ID.

        Checks against the coins list, matching by ID, symbol, or name.

        Args:
            name: User input (e.g., "bitcoin", "btc", "Bitcoin").

        Returns:
            CoinGecko coin ID string, or None if not found.
        """
        name_lower = name.lower().strip()

        # Common shortcuts
        shortcuts = {
            "btc": "bitcoin",
            "eth": "ethereum",
            "sol": "solana",
            "doge": "dogecoin",
            "ada": "cardano",
            "xrp": "ripple",
            "dot": "polkadot",
            "bnb": "binancecoin",
            "avax": "avalanche-2",
            "matic": "matic-network",
            "link": "chainlink",
            "ltc": "litecoin",
            "shib": "shiba-inu",
        }

        if name_lower in shortcuts:
            return shortcuts[name_lower]

        # Try direct ID match first
        if self._is_valid_coin_id(name_lower):
            return name_lower

        # Fetch and search the full coins list
        coins_list = self._get_coins_list()
        if not coins_list:
            # Fallback: try using the name directly as ID
            return name_lower

        for coin in coins_list:
            if (
                coin.get("id", "").lower() == name_lower
                or coin.get("symbol", "").lower() == name_lower
                or coin.get("name", "").lower() == name_lower
            ):
                return coin["id"]

        return None

    def _is_valid_coin_id(self, coin_id: str) -> bool:
        """Check if a string looks like a valid CoinGecko ID."""
        return bool(coin_id) and all(
            c.isalnum() or c in "-_" for c in coin_id
        )

    def _get_coins_list(self) -> List[Dict[str, str]]:
        """
        Fetch and cache the full CoinGecko coins list.

        Returns:
            List of coin dictionaries with id, symbol, name.
        """
        if self._coins_list is not None:
            return self._coins_list

        try:
            with Spinner("Loading cryptocurrency database"):
                self._coins_list = self.client.get(
                    CRYPTO_COINS_LIST_URL, use_cache=True
                )
            return self._coins_list or []

        except APIError:
            logger.warning("Could not fetch coins list for resolution")
            return []

    def _parse_response(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse the CoinGecko coin response into a clean dictionary.

        Args:
            data: Raw JSON response from CoinGecko.

        Returns:
            Dictionary with formatted crypto data.
        """
        market = data.get("market_data", {})
        current_price = market.get("current_price", {})
        market_cap = market.get("market_cap", {})
        high_24h = market.get("high_24h", {})
        low_24h = market.get("low_24h", {})

        return {
            "id": data.get("id", "Unknown"),
            "name": data.get("name", "Unknown"),
            "symbol": data.get("symbol", "???").upper(),
            "current_price_usd": current_price.get("usd"),
            "market_cap_usd": market_cap.get("usd"),
            "market_cap_rank": data.get("market_cap_rank"),
            "price_change_24h": market.get("price_change_percentage_24h"),
            "price_change_7d": market.get("price_change_percentage_7d"),
            "price_change_30d": market.get("price_change_percentage_30d"),
            "high_24h_usd": high_24h.get("usd"),
            "low_24h_usd": low_24h.get("usd"),
            "circulating_supply": market.get("circulating_supply"),
            "total_supply": market.get("total_supply"),
            "max_supply": market.get("max_supply"),
            "ath_usd": market.get("ath", {}).get("usd"),
            "ath_change_percentage": market.get(
                "ath_change_percentage", {}
            ).get("usd"),
            "last_updated": data.get("last_updated", "N/A"),
        }

    def display_crypto(self, crypto: Dict[str, Any]) -> None:
        """
        Display cryptocurrency data in a beautiful formatted layout.

        Args:
            crypto: Parsed cryptocurrency dictionary.
        """
        name = crypto["name"]
        symbol = crypto["symbol"]
        rank = crypto.get("market_cap_rank", "N/A")

        # Title
        print_subheader(f"₿  {name} ({symbol})  •  Rank #{rank}")
        print()

        # Current Price
        price = crypto.get("current_price_usd")
        price_display = colorize(
            format_currency(price) if price else "N/A",
            f"{Colors.BOLD}{Colors.BRIGHT_GREEN}",
        )
        print(f"  {'💰 Current Price':<20} │ {price_display}")
        print()

        print_separator("·", 50, Colors.DIM)

        # Price Changes
        print_key_value(
            "📈 24h Change",
            format_percentage(crypto.get("price_change_24h")),
        )
        print_key_value(
            "📊 7d Change",
            format_percentage(crypto.get("price_change_7d")),
        )
        print_key_value(
            "📉 30d Change",
            format_percentage(crypto.get("price_change_30d")),
        )

        print_separator("·", 50, Colors.DIM)

        # 24h Range
        high = crypto.get("high_24h_usd")
        low = crypto.get("low_24h_usd")
        print_key_value(
            "⬆  24h High",
            format_currency(high) if high else "N/A",
        )
        print_key_value(
            "⬇  24h Low",
            format_currency(low) if low else "N/A",
        )

        print_separator("·", 50, Colors.DIM)

        # Market Data
        print_key_value(
            "🏦 Market Cap",
            format_large_number(crypto.get("market_cap_usd")),
        )
        print_key_value(
            "🔄 Circulating",
            format_number(crypto.get("circulating_supply"), 0)
            if crypto.get("circulating_supply")
            else "N/A",
        )
        print_key_value(
            "📦 Max Supply",
            format_number(crypto.get("max_supply"), 0)
            if crypto.get("max_supply")
            else "Unlimited",
        )

        print_separator("·", 50, Colors.DIM)

        # ATH
        ath = crypto.get("ath_usd")
        ath_change = crypto.get("ath_change_percentage")
        print_key_value(
            "🏆 All-Time High",
            f"{format_currency(ath) if ath else 'N/A'}  "
            f"{format_percentage(ath_change) if ath_change else ''}",
        )

        # Last Updated
        print_key_value("🕐 Last Updated", crypto.get("last_updated", "N/A"))

        print()

    def to_export_data(self, crypto: Dict[str, Any]) -> Dict[str, str]:
        """
        Convert crypto data to a flat dict for export.

        Args:
            crypto: Parsed crypto dictionary.

        Returns:
            Flat dictionary suitable for CSV/JSON export.
        """
        return {
            "Name": crypto["name"],
            "Symbol": crypto["symbol"],
            "Price (USD)": format_currency(crypto.get("current_price_usd")),
            "Market Cap": format_large_number(crypto.get("market_cap_usd")),
            "Market Rank": str(crypto.get("market_cap_rank", "N/A")),
            "24h Change (%)": f"{crypto.get('price_change_24h', 'N/A')}",
            "24h High (USD)": format_currency(crypto.get("high_24h_usd")),
            "24h Low (USD)": format_currency(crypto.get("low_24h_usd")),
            "Circulating Supply": format_number(
                crypto.get("circulating_supply"), 0
            ),
            "Max Supply": format_number(crypto.get("max_supply"), 0)
            if crypto.get("max_supply")
            else "Unlimited",
        }
