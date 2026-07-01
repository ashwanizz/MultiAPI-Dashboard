"""
News module for MultiAPI Dashboard.

Provides news search functionality with two backends:
  1. Primary: NewsData.io API (free key, no credit card)
  2. Fallback: Google News RSS (no key required)

Automatically falls back to RSS if no API key is configured
or if the primary API encounters errors.
"""

import xml.etree.ElementTree as ET
from datetime import datetime
from typing import Any, Dict, List, Optional

from api_client import APIClient, APIError
from config import (
    Colors,
    MAX_DESCRIPTION_LENGTH,
    NEWS_API_KEY,
    NEWS_API_URL,
    NEWS_ARTICLE_COUNT,
    NEWS_RSS_URL,
)
from logger import logger
from utils import (
    Spinner,
    colorize,
    dim,
    error,
    highlight,
    info,
    print_key_value,
    print_separator,
    print_subheader,
    success,
    truncate,
    warning,
)


class NewsService:
    """
    Service for searching and displaying news articles.

    Uses NewsData.io as the primary data source, with automatic
    fallback to Google News RSS when the API key is not configured
    or the primary API is unavailable.
    """

    def __init__(self, client: APIClient) -> None:
        """
        Initialize the NewsService.

        Args:
            client: Shared APIClient instance.
        """
        self.client = client

    def search_news(
        self,
        query: str,
        count: int = NEWS_ARTICLE_COUNT,
    ) -> Optional[List[Dict[str, str]]]:
        """
        Search for news articles by keyword.

        Tries the primary API first, falls back to RSS on failure.

        Args:
            query: Search keyword or topic.
            count: Maximum number of articles to return.

        Returns:
            List of article dictionaries, or None on error.
        """
        # Try primary API if key is configured
        if NEWS_API_KEY:
            articles = self._fetch_from_newsdata(query, count)
            if articles is not None:
                return articles
            print(f"  {warning('⚠ Primary news API failed. Using fallback...')}")

        # Fallback to Google News RSS
        return self._fetch_from_rss(query, count)

    def _fetch_from_newsdata(
        self, query: str, count: int
    ) -> Optional[List[Dict[str, str]]]:
        """
        Fetch news from NewsData.io API.

        Args:
            query: Search keyword.
            count: Maximum articles to return.

        Returns:
            List of article dicts, or None on failure.
        """
        try:
            with Spinner(f"Searching news for '{query}'"):
                data = self.client.get(
                    NEWS_API_URL,
                    params={
                        "apikey": NEWS_API_KEY,
                        "q": query,
                        "language": "en",
                        "size": str(min(count, 10)),
                    },
                    use_cache=True,
                )

            if data.get("status") != "success":
                logger.warning(f"NewsData API returned non-success status")
                return None

            results = data.get("results", [])
            if not results:
                print(f"\n  {warning('⚠ No articles found for this topic.')}")
                return []

            articles = []
            for item in results[:count]:
                articles.append({
                    "title": item.get("title", "No Title"),
                    "source": item.get("source_name", item.get("source_id", "Unknown")),
                    "author": item.get("creator", ["Unknown"])[0]
                    if item.get("creator")
                    else "Unknown",
                    "published": self._format_date(item.get("pubDate", "")),
                    "description": item.get("description", "No description available."),
                    "url": item.get("link", ""),
                    "category": ", ".join(item.get("category", []) or []),
                })

            logger.info(f"NewsData: {len(articles)} articles for '{query}'")
            return articles

        except APIError as e:
            logger.error(f"NewsData API error: {e.message}")
            return None

        except Exception as e:
            logger.error(f"NewsData unexpected error: {e}")
            return None

    def _fetch_from_rss(
        self, query: str, count: int
    ) -> Optional[List[Dict[str, str]]]:
        """
        Fetch news from Google News RSS feed (fallback).

        No API key required. Parses XML/RSS feed.

        Args:
            query: Search keyword.
            count: Maximum articles to return.

        Returns:
            List of article dicts, or None on failure.
        """
        try:
            url = NEWS_RSS_URL.format(query=query)

            with Spinner(f"Searching news for '{query}'"):
                xml_text = self.client.get_text(url)

            # Parse XML
            root = ET.fromstring(xml_text)
            channel = root.find("channel")

            if channel is None:
                print(f"\n  {warning('⚠ No news results found.')}")
                return []

            items = channel.findall("item")
            if not items:
                print(f"\n  {warning('⚠ No articles found for this topic.')}")
                return []

            articles = []
            for item in items[:count]:
                title = item.findtext("title", "No Title")
                # Google News appends " - Source" to titles
                source = "Google News"
                if " - " in title:
                    parts = title.rsplit(" - ", 1)
                    title = parts[0]
                    source = parts[1] if len(parts) > 1 else "Google News"

                pub_date = item.findtext("pubDate", "")

                articles.append({
                    "title": title,
                    "source": source,
                    "author": "N/A",
                    "published": self._format_rss_date(pub_date),
                    "description": item.findtext("description", "No description available."),
                    "url": item.findtext("link", ""),
                    "category": "",
                })

            logger.info(
                f"RSS Fallback: {len(articles)} articles for '{query}'"
            )
            return articles

        except APIError as e:
            print(f"\n  {error(f'⚠ {e.message}')}")
            logger.error(f"RSS fetch failed: {e.message}")
            return None

        except ET.ParseError as e:
            print(f"\n  {error('⚠ Failed to parse news feed.')}")
            logger.error(f"RSS XML parse error: {e}")
            return None

        except Exception as e:
            print(f"\n  {error('⚠ An unexpected error occurred.')}")
            logger.error(f"RSS unexpected error: {e}")
            return None

    def display_news(self, articles: List[Dict[str, str]]) -> None:
        """
        Display news articles in a beautiful formatted layout.

        Args:
            articles: List of article dictionaries.
        """
        if not articles:
            print(f"\n  {warning('No articles to display.')}")
            return

        print_subheader(f"📰 Latest News  ({len(articles)} articles)")

        for i, article in enumerate(articles, 1):
            print()
            # Article number and title
            print(
                f"  {colorize(f'[{i}]', Colors.BRIGHT_CYAN)} "
                f"{highlight(article['title'])}"
            )

            # Source and author
            source_text = colorize(article["source"], Colors.BRIGHT_MAGENTA)
            author_text = article.get("author", "N/A")
            print(f"      📌 {source_text}  •  ✍  {author_text}")

            # Published date
            print(
                f"      📅 {colorize(article['published'], Colors.BRIGHT_YELLOW)}"
            )

            # Description
            desc = truncate(
                article.get("description", ""), MAX_DESCRIPTION_LENGTH
            )
            # Strip any HTML tags from description
            desc = self._strip_html(desc)
            if desc and desc != "N/A":
                print(f"      {dim(desc)}")

            # URL
            url = article.get("url", "")
            if url:
                print(f"      🔗 {colorize(url, Colors.UNDERLINE)}")

            if i < len(articles):
                print_separator("·", 55, Colors.DIM)

        print()

    def filter_by_source(
        self, articles: List[Dict[str, str]], source: str
    ) -> List[Dict[str, str]]:
        """
        Filter articles by source name.

        Args:
            articles: List of article dictionaries.
            source: Source name to filter by (case-insensitive).

        Returns:
            Filtered list of articles.
        """
        source_lower = source.lower()
        filtered = [
            a for a in articles
            if source_lower in a.get("source", "").lower()
        ]
        logger.info(
            f"Filtered {len(articles)} articles to {len(filtered)} "
            f"by source: '{source}'"
        )
        return filtered

    def get_available_sources(
        self, articles: List[Dict[str, str]]
    ) -> List[str]:
        """
        Get unique source names from a list of articles.

        Args:
            articles: List of article dictionaries.

        Returns:
            Sorted list of unique source names.
        """
        sources = set(a.get("source", "Unknown") for a in articles)
        return sorted(sources)

    @staticmethod
    def _format_date(date_str: str) -> str:
        """Format a NewsData.io date string to a readable format."""
        if not date_str:
            return "N/A"
        try:
            # NewsData format: "2024-01-15 10:30:00"
            dt = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
            return dt.strftime("%b %d, %Y  %I:%M %p")
        except (ValueError, TypeError):
            return date_str

    @staticmethod
    def _format_rss_date(date_str: str) -> str:
        """Format an RSS pubDate string to a readable format."""
        if not date_str:
            return "N/A"
        try:
            # RSS format: "Mon, 15 Jan 2024 10:30:00 GMT"
            dt = datetime.strptime(
                date_str, "%a, %d %b %Y %H:%M:%S %Z"
            )
            return dt.strftime("%b %d, %Y  %I:%M %p")
        except (ValueError, TypeError):
            # Try without timezone
            try:
                # Sometimes the format varies
                parts = date_str.rsplit(" ", 1)
                dt = datetime.strptime(
                    parts[0], "%a, %d %b %Y %H:%M:%S"
                )
                return dt.strftime("%b %d, %Y  %I:%M %p")
            except (ValueError, TypeError):
                return date_str

    @staticmethod
    def _strip_html(text: str) -> str:
        """Remove HTML tags from text."""
        import re
        clean = re.sub(r"<[^>]+>", "", text)
        clean = clean.replace("&amp;", "&")
        clean = clean.replace("&lt;", "<")
        clean = clean.replace("&gt;", ">")
        clean = clean.replace("&quot;", '"')
        clean = clean.replace("&#39;", "'")
        clean = clean.replace("&nbsp;", " ")
        return clean.strip()

    def to_export_data(
        self, articles: List[Dict[str, str]]
    ) -> List[Dict[str, str]]:
        """
        Convert articles to export-ready format.

        Args:
            articles: List of article dictionaries.

        Returns:
            List of flat dictionaries for CSV/JSON export.
        """
        return [
            {
                "Title": a.get("title", "N/A"),
                "Source": a.get("source", "N/A"),
                "Author": a.get("author", "N/A"),
                "Published": a.get("published", "N/A"),
                "Description": a.get("description", "N/A"),
                "URL": a.get("url", "N/A"),
            }
            for a in articles
        ]
