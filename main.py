"""
MultiAPI Dashboard — Main Entry Point

A command-line application that integrates Weather, Cryptocurrency,
and News APIs into a unified, menu-driven dashboard.

Features:
    ✓ Real-time weather data (wttr.in)
    ✓ Cryptocurrency prices (CoinGecko)
    ✓ News search (NewsData.io + Google News RSS)
    ✓ Persistent search history
    ✓ CSV & JSON export
    ✓ Beautiful ANSI-colored CLI

Author: Ashwani
Version: 1.0.0
License: MIT
"""

import sys
from typing import Any, Dict

from api_client import APIClient
from config import APP_NAME, APP_VERSION, Colors
from crypto import CryptoService
from exporter import Exporter
from history import SearchHistory
from logger import logger
from news import NewsService
from utils import (
    colorize,
    confirm,
    dim,
    error,
    get_input,
    get_menu_choice,
    highlight,
    info,
    press_enter_to_continue,
    print_banner,
    print_header,
    print_separator,
    success,
    warning,
)
from weather import WeatherService


class MultiAPIDashboard:
    """
    Main application class for the MultiAPI Dashboard.

    Orchestrates the menu system, delegates to feature services,
    and manages shared state like search history and last results.
    """

    def __init__(self) -> None:
        """Initialize all services and shared state."""
        # Shared API client
        self.client = APIClient()

        # Feature services
        self.weather = WeatherService(self.client)
        self.crypto = CryptoService(self.client)
        self.news = NewsService(self.client)

        # Support modules
        self.history = SearchHistory()
        self.exporter = Exporter()

        # Last results for export
        self._last_results: Dict[str, Any] = {
            "weather": None,
            "crypto": None,
            "news": None,
            "history": None,
        }

        logger.info(f"{APP_NAME} v{APP_VERSION} initialized")

    def run(self) -> None:
        """
        Main application loop.

        Displays the menu and routes user selections to
        the appropriate feature handler.
        """
        print_banner()

        while True:
            try:
                self._show_main_menu()
                choice = get_menu_choice(6)

                if choice == 1:
                    self._handle_weather()
                elif choice == 2:
                    self._handle_crypto()
                elif choice == 3:
                    self._handle_news()
                elif choice == 4:
                    self._handle_history()
                elif choice == 5:
                    self._handle_export()
                elif choice == 6:
                    self._exit()
                # Invalid input handled by get_menu_choice

            except KeyboardInterrupt:
                self._exit()

    # ── Menu Display ─────────────────────────────────────────

    def _show_main_menu(self) -> None:
        """Display the styled main menu."""
        print()
        print_separator("═", 50, Colors.BRIGHT_CYAN)
        print(
            colorize(
                f"  {APP_NAME} v{APP_VERSION}", f"{Colors.BOLD}{Colors.BRIGHT_CYAN}"
            )
        )
        print_separator("═", 50, Colors.BRIGHT_CYAN)
        print()

        menu_items = [
            ("1", "🌤  Weather Information", Colors.BRIGHT_CYAN),
            ("2", "₿  Cryptocurrency Prices", Colors.BRIGHT_YELLOW),
            ("3", "📰 Latest News", Colors.BRIGHT_MAGENTA),
            ("4", "📋 Search History", Colors.BRIGHT_GREEN),
            ("5", "📤 Export Results", Colors.BRIGHT_BLUE),
            ("6", "🚪 Exit", Colors.BRIGHT_RED),
        ]

        for num, label, color in menu_items:
            print(
                f"    {colorize(f'[{num}]', color)} {label}"
            )

        print()

    # ── Feature Handlers ─────────────────────────────────────

    def _handle_weather(self) -> None:
        """Handle the weather search flow."""
        print_header("🌤  Weather Information")

        while True:
            city = get_input("Enter city name (or 'back' to return)")
            if city.lower() in ("back", "b", "quit", "q"):
                return

            result = self.weather.get_weather(city)

            if result:
                self.weather.display_weather(result)
                self.history.add_entry("Weather", city, "Success")

                # Store for export
                export_data = self.weather.to_export_data(result)
                self._last_results["weather"] = export_data

                # Offer export
                if confirm("Export this result?"):
                    self.exporter.prompt_export(export_data, "weather")
            else:
                self.history.add_entry("Weather", city, "Error")

            print()
            if not confirm("Search another city?"):
                return

    def _handle_crypto(self) -> None:
        """Handle the cryptocurrency search flow."""
        print_header("₿  Cryptocurrency Prices")

        print(
            f"  {dim('Examples: bitcoin, ethereum, solana, dogecoin, cardano')}"
        )
        print(
            f"  {dim('Shortcuts: btc, eth, sol, doge, ada, xrp, bnb')}"
        )
        print()

        while True:
            name = get_input("Enter cryptocurrency name (or 'back' to return)")
            if name.lower() in ("back", "b", "quit", "q"):
                return

            result = self.crypto.get_crypto(name)

            if result:
                self.crypto.display_crypto(result)
                self.history.add_entry("Crypto", name, "Success")

                # Store for export
                export_data = self.crypto.to_export_data(result)
                self._last_results["crypto"] = export_data

                # Offer export
                if confirm("Export this result?"):
                    self.exporter.prompt_export(export_data, "crypto")
            else:
                self.history.add_entry("Crypto", name, "Error")

            print()
            if not confirm("Search another cryptocurrency?"):
                return

    def _handle_news(self) -> None:
        """Handle the news search flow."""
        print_header("📰 Latest News")

        print(
            f"  {dim('Examples: technology, AI, sports, business, India')}"
        )
        print()

        while True:
            query = get_input("Enter search topic (or 'back' to return)")
            if query.lower() in ("back", "b", "quit", "q"):
                return

            articles = self.news.search_news(query)

            if articles is not None and len(articles) > 0:
                self.news.display_news(articles)
                self.history.add_entry("News", query, "Success")

                # Store for export
                export_data = self.news.to_export_data(articles)
                self._last_results["news"] = export_data

                # Offer source filtering
                sources = self.news.get_available_sources(articles)
                if len(sources) > 1:
                    print(
                        f"  {info('Available sources:')} "
                        f"{', '.join(sources)}"
                    )
                    if confirm("Filter articles by source?"):
                        source = get_input("Enter source name")
                        filtered = self.news.filter_by_source(articles, source)
                        if filtered:
                            self.news.display_news(filtered)
                            export_data = self.news.to_export_data(filtered)
                            self._last_results["news"] = export_data
                        else:
                            print(
                                f"  {warning('No articles from that source.')}"
                            )

                # Offer export
                if confirm("Export these results?"):
                    self.exporter.prompt_export(export_data, "news")

            elif articles is not None:
                self.history.add_entry("News", query, "No Results")
            else:
                self.history.add_entry("News", query, "Error")

            print()
            if not confirm("Search another topic?"):
                return

    def _handle_history(self) -> None:
        """Handle the search history display."""
        self.history.display()

        # Update export data
        history_data = self.history.get_all()
        if history_data:
            self._last_results["history"] = history_data

        press_enter_to_continue()

    def _handle_export(self) -> None:
        """Handle the export menu."""
        # Update history export data
        history_data = self.history.get_all()
        if history_data:
            self._last_results["history"] = history_data

        self.exporter.show_export_menu(self._last_results)
        press_enter_to_continue()

    def _exit(self) -> None:
        """Clean exit with farewell message."""
        print()
        print_separator("═", 50, Colors.BRIGHT_CYAN)
        print(
            colorize(
                "  👋 Thank you for using MultiAPI Dashboard!",
                f"{Colors.BOLD}{Colors.BRIGHT_CYAN}",
            )
        )
        print(
            colorize(
                "  Have a great day!",
                Colors.BRIGHT_GREEN,
            )
        )
        print_separator("═", 50, Colors.BRIGHT_CYAN)
        print()

        logger.info("Application exited gracefully")
        sys.exit(0)


# ── Entry Point ──────────────────────────────────────────────

def main() -> None:
    """Application entry point."""
    try:
        app = MultiAPIDashboard()
        app.run()
    except KeyboardInterrupt:
        print(f"\n\n  {info('👋 Goodbye!')}")
        sys.exit(0)
    except Exception as e:
        logger.critical(f"Fatal error: {e}", exc_info=True)
        print(f"\n  {error(f'💥 Fatal error: {e}')}")
        print(f"  {dim('Check logs/api.log for details.')}")
        sys.exit(1)


if __name__ == "__main__":
    main()
