# Media-Lab: Gesundheitsbericht der Mediathek
# Startpunkt für Termin 3 (12. Dezember).
# Die Daten beschreiben die vier Testfilme in media/movies.
# Am 19. Dezember lesen wir sie mit ffprobe direkt aus den Dateien.

import argparse
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Stream:
    codec_type: str  # "video", "audio" oder "subtitle"
    codec_name: str
    language: str | None = None
    channels: int = 0
    bit_depth: int = 0


@dataclass
class MediaFile:
    file_name: str
    duration_seconds: int
    streams: list[Stream]


library = [
    MediaFile("Direct Play H264 AAC (2026).mp4", 20, [
        Stream("video", "h264", bit_depth=8),
        Stream("audio", "aac", language="eng", channels=2),
    ]),
    MediaFile("HEVC 10bit AC3 Surround (2026).mkv", 20, [
        Stream("video", "hevc", bit_depth=10),
        Stream("audio", "ac3", language="eng", channels=6),
    ]),
    MediaFile("H264 DTS Audio (2026).mkv", 20, [
        Stream("video", "h264", bit_depth=8),
        Stream("audio", "dts", language="eng", channels=2),
    ]),
    MediaFile("H264 ASS Subtitles (2026).mkv", 20, [
        Stream("video", "h264", bit_depth=8),
        Stream("audio", "aac", language="eng", channels=2),
        Stream("subtitle", "ass", language="deu"),
    ]),
]


def streams_of_type(media_file: MediaFile, codec_type: str) -> list[Stream]:
    return [stream for stream in media_file.streams if stream.codec_type == codec_type]


def needs_transcoding(media_file: MediaFile) -> list[str]:
    reasons = []
    for stream in streams_of_type(media_file, "video"):
        if stream.codec_name != "h264":
            reasons.append(f"Videocodec {stream.codec_name} statt h264")
        if stream.bit_depth > 8:
            reasons.append(f"Farbtiefe {stream.bit_depth} Bit über 8 Bit")
    for stream in streams_of_type(media_file, "audio"):
        if stream.codec_name in ("dts", "truehd"):
            reasons.append(f"Nicht unterstützter Audiocodec {stream.codec_name}")
    return reasons


BASE_DIR = Path(__file__).resolve().parent


def default_video() -> Path:
    name = "BigBuckBunny_320x180.mp4"
    for folder in (Path.cwd(), Path.home(), BASE_DIR):
        video = folder / "Downloads" / name
        if video.is_file():
            return video
    sample = next((BASE_DIR / "media" / "movies").rglob("*.mp4"), None)
    if sample is None:
        raise SystemExit("Kein Testfilm gefunden. Gib mit --probe einen Videopfad an.")
    print(f"{name} fehlt. Verwende den lokalen Testfilm.")
    return sample


def export_probe(video: Path) -> None:
    if not video.is_file():
        raise SystemExit(f"Video nicht gefunden: {video}")
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        packages = Path.home() / "AppData/Local/Microsoft/WinGet/Packages"
        ffprobe = next(packages.glob("Gyan.FFmpeg*/**/bin/ffprobe.exe"), None)
    if not ffprobe:
        raise SystemExit("ffprobe nicht gefunden. Prüfe die FFmpeg-Installation und den PATH.")
    output = BASE_DIR / "output.json"
    print(f"Analysiere: {video}")
    try:
        result = subprocess.run([
            ffprobe, "-v", "error", "-print_format", "json",
            "-show_format", "-show_streams", str(video),
        ], check=True, stdout=subprocess.PIPE)
        output.write_bytes(result.stdout)
    except OSError as error:
        raise SystemExit(str(error)) from None
    except subprocess.CalledProcessError:
        raise SystemExit(f"ffprobe konnte {video} nicht analysieren.") from None
    print(f"Metadaten gespeichert in {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--probe", nargs="?", type=Path, metavar="VIDEO",
        const=None, default=argparse.SUPPRESS,
        help="Format und Streams mit ffprobe in output.json speichern",
    )
    args = parser.parse_args()
    if not hasattr(args, "probe"):
        for media_file in library:
            reasons = needs_transcoding(media_file)
            if reasons:
                print("transcode:", media_file.file_name, "-", ", ".join(reasons))
            else:
                print("direct:", media_file.file_name)
    export_probe(getattr(args, "probe", None) or default_video())
