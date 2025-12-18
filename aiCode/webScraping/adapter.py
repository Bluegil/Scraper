"""Adapter module to expose scraper/storage classes for the workflow.

This module centralizes the logic to pick the appropriate Scraper and Storage
implementations, preferring the external `ft_trend_analyzer` package when
available, otherwise falling back to the local `finalScrape` implementations.
"""
try:
    from ft_trend_analyzer import FTResearchScraper as FTResearchScraper  # type: ignore
    from ft_trend_analyzer import DataStorage as DataStorage  # type: ignore
except Exception:
    # fallback to local implementations
    from aiCode.webScraping.finalScrape import FTResearchScraper, DataStorage

__all__ = ["FTResearchScraper", "DataStorage"]
