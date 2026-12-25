import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from downloader import YouTubeDownloader, extract_local_audio, main


class LocalAudioValidationTests(unittest.TestCase):
    def test_missing_source_does_not_start_ffmpeg(self):
        with tempfile.TemporaryDirectory() as folder:
            with patch("downloader.subprocess.run") as run:
                with self.assertRaises(FileNotFoundError):
                    extract_local_audio(Path(folder) / "missing.mp4", Path(folder))
            run.assert_not_called()

    def test_missing_ffmpeg_has_a_clear_error(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "video.mp4"
            source.touch()
            with patch.object(YouTubeDownloader, "_find_ffmpeg", return_value=None):
                with self.assertRaisesRegex(RuntimeError, "FFmpeg"):
                    extract_local_audio(source, Path(folder))

    def test_local_mode_never_reads_the_url_list_or_downloads(self):
        with patch("sys.argv", ["downloader.py", "--local-file", "video.mp4"]):
            with patch("downloader.extract_local_audio", return_value=Path("video.mka")):
                with patch("downloader.load_urls") as load_urls:
                    with patch("downloader.YoutubeDL") as youtube:
                        with contextlib.redirect_stdout(io.StringIO()):
                            self.assertEqual(main(), 0)
        load_urls.assert_not_called()
        youtube.assert_not_called()


class LocalAudioIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        location = YouTubeDownloader._find_ffmpeg()
        if location is None:
            raise unittest.SkipTest("FFmpeg indisponível")
        suffix = ".exe" if sys.platform == "win32" else ""
        cls.ffmpeg = str(Path(location) / f"ffmpeg{suffix}")
        cls.ffprobe = str(Path(location) / f"ffprobe{suffix}")
        if not Path(cls.ffprobe).is_file():
            raise unittest.SkipTest("FFprobe indisponível")

    def setUp(self):
        self.workspace = tempfile.TemporaryDirectory()
        self.addCleanup(self.workspace.cleanup)
        self.folder = Path(self.workspace.name)
        self.source = self.folder / "video com espaço.mp4"
        subprocess.run(
            [
                self.ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error",
                "-f", "lavfi", "-i", "color=c=black:s=32x32:r=10:d=0.3",
                "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo:d=0.3",
                "-c:v", "mpeg4", "-c:a", "aac", "-shortest", str(self.source),
            ],
            check=True, capture_output=True,
        )
        self.original = self.source.read_bytes()

    def streams(self, filename):
        result = subprocess.run(
            [self.ffprobe, "-v", "error", "-show_streams", "-of", "json", str(filename)],
            check=True, capture_output=True, encoding="utf-8",
        )
        return json.loads(result.stdout)["streams"]

    def test_best_preserves_codec_and_original_video(self):
        output = extract_local_audio(self.source, self.folder / "output")
        streams = self.streams(output)
        self.assertEqual(output.suffix, ".mka")
        self.assertEqual(len(streams), 1)
        self.assertEqual(streams[0]["codec_type"], "audio")
        self.assertEqual(streams[0]["codec_name"], "aac")
        self.assertEqual(self.source.read_bytes(), self.original)

    def test_all_explicit_audio_formats_produce_only_audio(self):
        expected_codecs = {
            "mp3": "mp3", "m4a": "aac", "opus": "opus",
            "wav": "pcm_s16le", "flac": "flac",
        }
        for audio_format, codec in expected_codecs.items():
            with self.subTest(audio_format=audio_format):
                output = extract_local_audio(self.source, self.folder / "output", audio_format)
                streams = self.streams(output)
                self.assertEqual(output.suffix, f".{audio_format}")
                self.assertEqual(len(streams), 1)
                self.assertEqual(streams[0]["codec_type"], "audio")
                self.assertEqual(streams[0]["codec_name"], codec)
        self.assertEqual(self.source.read_bytes(), self.original)

    def test_existing_audio_is_not_overwritten(self):
        output = self.folder / f"{self.source.stem}.mp3"
        output.write_bytes(b"existing audio")
        with self.assertRaises(FileExistsError):
            extract_local_audio(self.source, self.folder, "mp3")
        self.assertEqual(output.read_bytes(), b"existing audio")
        self.assertEqual(self.source.read_bytes(), self.original)

    def test_video_without_audio_reports_failure(self):
        silent_video = self.folder / "without-audio.mp4"
        subprocess.run(
            [
                self.ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error",
                "-i", str(self.source), "-an", "-c:v", "copy", str(silent_video),
            ],
            check=True, capture_output=True,
        )
        with self.assertRaisesRegex(RuntimeError, "extrair"):
            extract_local_audio(silent_video, self.folder / "output")


if __name__ == "__main__":
    unittest.main()
