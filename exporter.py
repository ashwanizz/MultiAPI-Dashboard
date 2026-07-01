"""
Export module for MultiAPI Dashboard.

Provides functionality to export search results to CSV and JSON
formats, saved in the exports/ directory with timestamped filenames.
"""

import csv
import json
import os
from datetime import datetime
from typing import Any, Dict, List

from config import Colors, EXPORTS_DIR
from logger import logger
from utils import (
    colorize,
    dim,
    error,
    get_input,
    get_menu_choice,
    highlight,
    info,
    print_header,
    print_separator,
    success,
    warning,
)


class Exporter:
    """
    Handles exporting search results to CSV and JSON formats.

    All exports are saved to the exports/ directory with
    timestamped filenames for easy identification.
    """

    def __init__(self) -> None:
        """Initialize the Exporter and ensure export directory exists."""
        os.makedirs(EXPORTS_DIR, exist_ok=True)

    def export(
        self,
        data: Any,
        data_type: str,
        fmt: str = "csv",
    ) -> str:
        """
        Export data to the specified format.

        Args:
            data: The data to export (dict or list of dicts).
            data_type: Type label (e.g., "weather", "crypto", "news").
            fmt: Export format — "csv" or "json".

        Returns:
            Path to the exported file.
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{data_type}_{timestamp}.{fmt}"
        filepath = os.path.join(EXPORTS_DIR, filename)

        try:
            if fmt == "csv":
                self._export_csv(data, filepath)
            elif fmt == "json":
                self._export_json(data, filepath)
            else:
                raise ValueError(f"Unsupported format: {fmt}")

            logger.info(f"Data exported to: {filepath}")
            print(f"\n  {success(f'✓ Exported successfully!')}")
            print(f"  {info(f'📁 File: {filepath}')}")
            return filepath

        except Exception as e:
            logger.error(f"Export failed: {e}")
            print(f"\n  {error(f'⚠ Export failed: {e}')}")
            return ""

    def _export_csv(self, data: Any, filepath: str) -> None:
        """
        Export data to CSV format.

        Args:
            data: Dict or list of dicts to export.
            filepath: Target file path.
        """
        # Normalize to list of dicts
        if isinstance(data, dict):
            rows = [data]
        elif isinstance(data, list):
            rows = data
        else:
            raise ValueError("Data must be a dict or list of dicts")

        if not rows:
            raise ValueError("No data to export")

        # Get fieldnames from the first row
        fieldnames = list(rows[0].keys())

        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)

    def _export_json(self, data: Any, filepath: str) -> None:
        """
        Export data to JSON format.

        Args:
            data: Any JSON-serializable data.
            filepath: Target file path.
        """
        export_data = {
            "exported_at": datetime.now().isoformat(),
            "source": "MultiAPI Dashboard",
            "data": data,
        }

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)

    def prompt_export(
        self,
        data: Any,
        data_type: str,
    ) -> None:
        """
        Interactive export prompt — asks user for format choice.

        Args:
            data: The data to export.
            data_type: Type label for the filename.
        """
        if not data:
            print(f"\n  {warning('⚠ No data available to export.')}")
            return

        print(f"\n  {info('📤 Export Options:')}")
        print(f"    {colorize('1.', Colors.BRIGHT_CYAN)} Export as CSV")
        print(f"    {colorize('2.', Colors.BRIGHT_CYAN)} Export as JSON")
        print(f"    {colorize('3.', Colors.BRIGHT_CYAN)} Export Both")
        print(f"    {colorize('4.', Colors.BRIGHT_CYAN)} Cancel")

        choice = get_menu_choice(4)

        if choice == 1:
            self.export(data, data_type, "csv")
        elif choice == 2:
            self.export(data, data_type, "json")
        elif choice == 3:
            self.export(data, data_type, "csv")
            self.export(data, data_type, "json")
        elif choice == 4:
            print(f"  {dim('Export cancelled.')}")

    def show_export_menu(self, last_results: Dict[str, Any]) -> None:
        """
        Show the main export menu with all available data.

        Args:
            last_results: Dictionary of last search results by type.
        """
        print_header("📤 Export Results")

        available = []
        if last_results.get("weather"):
            available.append(("Weather Data", "weather", last_results["weather"]))
        if last_results.get("crypto"):
            available.append(("Crypto Data", "crypto", last_results["crypto"]))
        if last_results.get("news"):
            available.append(("News Data", "news", last_results["news"]))
        if last_results.get("history"):
            available.append(("Search History", "history", last_results["history"]))

        if not available:
            print(f"  {warning('⚠ No data available to export.')}")
            print(f"  {dim('Perform some searches first, then come back here.')}")
            return

        print(f"  {info('Available data to export:')}")
        print()

        for i, (label, _, _) in enumerate(available, 1):
            print(f"    {colorize(f'{i}.', Colors.BRIGHT_CYAN)} {label}")
        print(f"    {colorize(f'{len(available) + 1}.', Colors.BRIGHT_CYAN)} Export All")
        print(f"    {colorize(f'{len(available) + 2}.', Colors.BRIGHT_CYAN)} Cancel")

        choice = get_menu_choice(len(available) + 2)

        if choice == len(available) + 2:
            print(f"  {dim('Export cancelled.')}")
            return

        if choice == len(available) + 1:
            # Export all
            for label, dtype, data in available:
                print(f"\n  {info(f'Exporting {label}...')}")
                self.export(data, dtype, "csv")
                self.export(data, dtype, "json")
            return

        if 1 <= choice <= len(available):
            label, dtype, data = available[choice - 1]
            self.prompt_export(data, dtype)
