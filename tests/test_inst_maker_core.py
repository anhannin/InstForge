import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from inst_maker_app.core.config import AppSettings
from inst_maker_app.core.downloader import build_ytdlp_command, safe_filename
from inst_maker_app.core.converter import build_ffmpeg_convert_command
from inst_maker_app.core.pipeline import InstPipeline, JobRequest


class InstMakerCoreTests(unittest.TestCase):
    def test_safe_filename_removes_forbidden_characters(self):
        self.assertEqual(safe_filename('A/B:*?"<>|  Song'), 'A B Song')

    def test_ytdlp_command_saves_requested_mp3_name(self):
        cmd = build_ytdlp_command(
            ytdlp_bin=Path('yt-dlp'),
            ffmpeg_bin=Path('ffmpeg'),
            url='https://youtu.be/x',
            output_template=Path('downloads/My Song.%(ext)s'),
        )
        self.assertEqual(cmd[:2], ['yt-dlp', '-x'])
        self.assertIn('--audio-format', cmd)
        self.assertIn('mp3', cmd)
        self.assertIn('--ffmpeg-location', cmd)
        self.assertIn('downloads/My Song.%(ext)s', cmd)

    def test_ffmpeg_mp3_command_uses_selected_bitrate(self):
        cmd = build_ffmpeg_convert_command(
            ffmpeg_bin=Path('ffmpeg'),
            input_file=Path('inst.flac'),
            output_file=Path('inst.mp3'),
            output_format='MP3',
            mp3_bitrate='320k',
        )
        self.assertEqual(cmd[:3], ['ffmpeg', '-y', '-hide_banner'])
        self.assertIn('libmp3lame', cmd)
        self.assertIn('320k', cmd)

    @patch('inst_maker_app.core.pipeline.run_command')
    def test_pipeline_processes_local_file_to_final_output(self, run_command):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            source = tmp_path / 'song.mp3'
            source.write_bytes(b'audio')
            settings = AppSettings(
                app_dir=tmp_path,
                output_dir=tmp_path / 'out',
                model_preset='instrumental_clean',
                output_format='MP3',
                mp3_bitrate='256k',
            )
            pipeline = InstPipeline(settings)
            request = JobRequest(source_type='file', source=str(source), title='My Inst')

            def fake_run(command, progress=None):
                if 'audio-separator' in str(command[0]):
                    (tmp_path / 'work' / 'My Inst.separated' / 'My Inst inst best.flac').write_bytes(b'flac')

            run_command.side_effect = fake_run
            final_path = pipeline.run(request, progress=lambda message: None)

            self.assertEqual(final_path, tmp_path / 'out' / 'My Inst inst.mp3')
            commands = [' '.join(call.args[0]) for call in run_command.call_args_list]
            self.assertEqual(len(commands), 3)
            self.assertIn('ffmpeg', commands[0])
            self.assertIn('audio-separator', commands[1])
            self.assertIn('256k', commands[2])


if __name__ == '__main__':
    unittest.main()
