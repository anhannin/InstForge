import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.inst_downloader.youtube_mp3 import DownloadError, download_mp3, main


class DownloadMp3Tests(unittest.TestCase):
    def test_rejects_non_http_url_before_running_downloader(self):
        with self.assertRaises(ValueError):
            download_mp3("not-a-url")

    @patch("src.inst_downloader.youtube_mp3.shutil.which", return_value=None)
    def test_requires_ffmpeg_before_running_downloader(self, which):
        with self.assertRaisesRegex(DownloadError, "FFmpeg"):
            download_mp3("https://www.youtube.com/watch?v=abc123")

    @patch("importlib.util.find_spec", return_value=None)
    @patch("src.inst_downloader.youtube_mp3.shutil.which", return_value="/usr/bin/ffmpeg")
    def test_requires_yt_dlp_before_running_downloader(self, which, find_spec):
        with self.assertRaisesRegex(DownloadError, "yt-dlp"):
            download_mp3("https://www.youtube.com/watch?v=abc123")

    @patch("src.inst_downloader.youtube_mp3.subprocess.run")
    @patch("importlib.util.find_spec", return_value=object())
    @patch("src.inst_downloader.youtube_mp3.shutil.which", return_value="/usr/bin/ffmpeg")
    def test_downloads_best_audio_as_mp3_to_output_directory(self, which, find_spec, run):
        run.return_value = subprocess.CompletedProcess(args=[], returncode=0, stdout="ok", stderr="")
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "music"
            result = download_mp3("https://youtu.be/abc123", output_dir=out_dir)

            self.assertEqual(result, out_dir)
            self.assertTrue(out_dir.exists())
        cmd = run.call_args.args[0]
        self.assertEqual(cmd[:3], [sys.executable, "-m", "yt_dlp"])
        self.assertIn("-x", cmd)
        self.assertIn("--audio-format", cmd)
        self.assertIn("mp3", cmd)
        self.assertIn("--audio-quality", cmd)
        self.assertIn("0", cmd)
        self.assertIn("https://youtu.be/abc123", cmd)
        self.assertIn(str(out_dir / "%(title)s.%(ext)s"), cmd)

    @patch("src.inst_downloader.youtube_mp3.subprocess.run")
    @patch("importlib.util.find_spec", return_value=object())
    @patch("src.inst_downloader.youtube_mp3.shutil.which", return_value="/usr/bin/ffmpeg")
    def test_wraps_downloader_failure_with_stderr(self, which, find_spec, run):
        run.return_value = subprocess.CompletedProcess(args=[], returncode=1, stdout="", stderr="boom")
        with self.assertRaisesRegex(DownloadError, "boom"):
            download_mp3("https://www.youtube.com/watch?v=abc123")

    @patch("src.inst_downloader.youtube_mp3.download_mp3")
    def test_cli_passes_url_and_output_directory(self, downloader):
        downloader.return_value = Path("songs")
        exit_code = main(["https://youtu.be/abc123", "--output-dir", "songs"])
        self.assertEqual(exit_code, 0)
        downloader.assert_called_once_with("https://youtu.be/abc123", Path("songs"))


if __name__ == "__main__":
    unittest.main()
