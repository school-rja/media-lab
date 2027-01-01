# Media-Lab: Gesundheitsbericht der Mediathek


import argparse
from pathlib import Path
from colors import Colors
from catalogue import clients
from metadata_reader import read_media_file
from models import MediaFile, ClientProfile
from media_files import get_media_files
from extract_metadata import extract_metadata, probe_video


def transcoding_reasons(media_file: MediaFile, client: ClientProfile) -> list[str]:
    """Determine the reasons why a media file would need to be transcoded for a given client profile. Empty list if no transcoding is needed"""
    
    reasons = []
    for stream in media_file.streams:
        if stream.codec_type == "video":
            if stream.codec_name not in client.video_codecs:
                reasons.append(f"Video-Codec {stream.codec_name}")
            if stream.bit_depth > client.maximum_bit_depth:
                reasons.append(f"Farbtiefe {stream.bit_depth} Bit")
        elif stream.codec_type == "audio":
            if stream.codec_name not in client.audio_codecs:
                reasons.append(f"Audio-Codec {stream.codec_name}")
        elif stream.codec_type == "subtitle":
            if stream.codec_name not in client.subtitle_codecs:
                reasons.append(f"Untertitel {stream.codec_name} einbrennen")
    return reasons


def print_report(client: ClientProfile, library: list[MediaFile]) -> None:
    """Print a health report for a given client profile."""

    print(f"Gesundheitsbericht für: {client.name}")
    for media_file in library:
        reasons = transcoding_reasons(media_file, client)
        if reasons:
            print(f"  {Colors.BG_RED}UMWANDELN{Colors.END}  {Colors.BOLD}{media_file.file_name}{Colors.END}: {', '.join(reasons)}")
        else:
            print(f"  {Colors.BG_GREEN}OK{Colors.END}         {Colors.BOLD}{media_file.file_name}{Colors.END}")
    print()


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



def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--probe", nargs="?", type=Path, default=argparse.SUPPRESS,
                        help="Ein Video als output.json analysieren")
    args = parser.parse_args()
    if hasattr(args, "probe"):
        probe_video(args.probe or default_video(), BASE_DIR / "output.json")
        return

    library = []
    for video in get_media_files(str(BASE_DIR)):
        json_path = extract_metadata(video, BASE_DIR / "meta-data")
        media_file = read_media_file(str(json_path))
        library.append(media_file)

    for client in clients:
        print_report(client, library)


if __name__ == "__main__":
    main()
