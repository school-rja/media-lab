import json
import subprocess
from pathlib import Path


def probe_video(video: Path, output: Path) -> None:
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams",
         "-print_format", "json", video.name],
        cwd=video.resolve().parent, check=True, stdout=subprocess.PIPE,
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(result.stdout)


def extract_metadata(media_file_path: str, metadata_folder_path: Path) -> Path:
    video = Path(media_file_path)
    output = Path(metadata_folder_path) / (video.name + ".json")
    if output.exists() and output.stat().st_mtime_ns >= video.stat().st_mtime_ns:
        try:
            data = json.loads(output.read_bytes())
            if isinstance(data, dict) and "streams" in data and "format" in data:
                return output
        except ValueError:
            pass  # Beschädigte JSON-Datei erneut erstellen.

    print(f"Analysiere {video.name}")
    probe_video(video, output)
    return output
