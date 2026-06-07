"""Utilities for downloading audio assets for instrumental workflows."""

from .youtube_mp3 import DownloadError, download_mp3, main

__all__ = ["DownloadError", "download_mp3", "main"]
