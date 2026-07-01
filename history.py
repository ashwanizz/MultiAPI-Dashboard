"""
Search History module for MultiAPI Dashboard.

Persists every search query with timestamp, API used, and
status to a local JSON file for later review.
"""

import json
import os
from datetime import datetime
from typing import Any, Dict, List

from config import Colors, DATA_DIR
from logger import logger
from utils import (
    colorize,
    dim,
    error,
    highlight,
    info,
    print_header,
    print_separator,
    success,
    warning,
)


HISTORY_FILE = os.path.join(DATA_DIR, "history.json")


class SearchHistory:
    """
    Manages persistent search history for all API queries.

    History is stored as a JSON array in data/history.json.
    Each entry records the timestamp, API used, query, and result status.
    """

    def __init__(self) -> None:
        """Initialize SearchHistory and load existing data."""
        self._history: List[Dict[str, str]] = self._load()

    def add_entry(
        self,
        api_name: str,
        query: str,
        status: str = "Success",
    ) -> None:
        """
        Record a new search in the history.

        Args:
            api_name: Name of the API used (e.g., "Weather", "Crypto").
            query: The user's search query.
            status: Result status ("Success" or "Error").
        """
        now = datetime.now()
        entry = {
            "date": now.strftime("%Y-%m-%d"),
            "time": now.strftime("%H:%M:%S"),
            "api": api_name,
            "query": query,
            "status": status,
        }
        self._history.append(entry)
        self._save()
        logger.info(
            f"History recorded: [{api_name}] '{query}' → {status}"
        )

    def get_all(self) -> List[Dict[str, str]]:
        """
        Get all search history entries.

        Returns:
            List of history entry dictionaries.
        """
        return self._history.copy()

    def get_recent(self, count: int = 10) -> List[Dict[str, str]]:
        """
        Get the most recent search history entries.

        Args:
            count: Number of recent entries to return.

        Returns:
            List of most recent history entries.
        """
        return self._history[-count:]

    def clear(self) -> None:
        """Clear all search history."""
        self._history = []
        self._save()
        logger.info("Search history cleared")

    def display(self, count: int = 15) -> None:
        """
        Display search history in a formatted table.

        Args:
            count: Maximum number of entries to show.
        """
        entries = self.get_recent(count)

        if not entries:
            print(f"\n  {warning('📭 No search history yet.')}")
            print(f"  {dim('Start searching to build your history!')}")
            return

        print_header(f"📋 Search History  (Last {len(entries)} searches)")

        # Table header
        header = (
            f"  {colorize('  #', Colors.DIM)}  "
            f"{colorize('Date', Colors.BRIGHT_WHITE):<16} "
            f"{colorize('Time', Colors.BRIGHT_WHITE):<12} "
            f"{colorize('API', Colors.BRIGHT_WHITE):<12} "
            f"{colorize('Query', Colors.BRIGHT_WHITE):<25} "
            f"{colorize('Status', Colors.BRIGHT_WHITE)}"
        )
        print(header)
        print_separator("─", 80, Colors.DIM)

        for i, entry in enumerate(entries, 1):
            # Color the status
            status = entry.get("status", "Unknown")
            if status.lower() == "success":
                status_display = colorize("✓ Success", Colors.BRIGHT_GREEN)
            else:
                status_display = colorize("✗ Error", Colors.BRIGHT_RED)

            # Color the API name
            api = entry.get("api", "Unknown")
            api_colors = {
                "Weather": Colors.BRIGHT_CYAN,
                "Crypto": Colors.BRIGHT_YELLOW,
                "News": Colors.BRIGHT_MAGENTA,
            }
            api_color = api_colors.get(api, Colors.WHITE)
            api_display = colorize(api, api_color)

            # Query (truncated)
            query = entry.get("query", "N/A")
            if len(query) > 22:
                query = query[:19] + "..."

            print(
                f"  {colorize(f'{i:>3}', Colors.DIM)}  "
                f"{entry.get('date', 'N/A'):<16} "
                f"{entry.get('time', 'N/A'):<12} "
                f"{api_display:<{12 + len(api_color) + len(Colors.RESET)}} "
                f"{query:<25} "
                f"{status_display}"
            )

        print_separator("─", 80, Colors.DIM)
        print(
            f"  {dim(f'Total searches: {len(self._history)}')}"
        )

    def _load(self) -> List[Dict[str, str]]:
        """Load history from the JSON file."""
        try:
            if os.path.exists(HISTORY_FILE):
                with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        return data
            return []
        except (json.JSONDecodeError, IOError) as e:
            logger.warning(f"Could not load history: {e}")
            return []

    def _save(self) -> None:
        """Save history to the JSON file."""
        try:
            with open(HISTORY_FILE, "w", encoding="utf-8") as f:
                json.dump(self._history, f, indent=2, ensure_ascii=False)
        except IOError as e:
            logger.error(f"Could not save history: {e}")
