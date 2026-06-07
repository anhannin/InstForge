# YouTube MP3 Downloader Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build a tested Python CLI that downloads a YouTube link's audio as MP3.

**Architecture:** A small Python package wraps `yt-dlp` via subprocess and delegates MP3 conversion to FFmpeg. The wrapper validates inputs, checks dependencies, creates the output directory, and exposes both module and root-script CLIs.

**Tech Stack:** Python 3.8+, standard-library `argparse`/`subprocess`/`unittest`, external runtime tools `yt-dlp` and FFmpeg.

---

### Task 1: Core downloader behavior

**Files:**
- Create: `src/inst_downloader/youtube_mp3.py`
- Create: `tests/test_youtube_mp3.py`

**Step 1:** Write failing tests for URL validation, FFmpeg check, command construction, and subprocess failure wrapping.
**Step 2:** Run `python3 -m unittest tests.test_youtube_mp3 -v`; expect import failure because implementation does not exist.
**Step 3:** Implement minimal downloader code.
**Step 4:** Run tests again; expect pass.

### Task 2: CLI entry points and docs

**Files:**
- Create: `src/inst_downloader/__init__.py`
- Create: `src/inst_downloader/__main__.py`
- Create: `download_youtube_mp3.py`
- Create: `requirements.txt`
- Create: `README.md`
- Modify: `tests/test_youtube_mp3.py`

**Step 1:** Add failing CLI tests.
**Step 2:** Run targeted tests and verify failure.
**Step 3:** Implement CLI and documentation.
**Step 4:** Run all tests and compile check.
