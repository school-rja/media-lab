import json
from pathlib import Path

from models import MediaFile, Stream


def read_stream(stream_data: dict) -> Stream:
    # Fehlen die tags, suchen wir die Sprache in einem leeren Wörterbuch.
    language = stream_data.get("tags", {}).get("language")

    # Nur Videospuren haben eine Farbtiefe.
    bit_depth = 0
    if stream_data["codec_type"] == "video":
        pixel_format = stream_data.get("pix_fmt", "")
        if pixel_format.endswith(("10le", "10be")):
            bit_depth = 10
        else:
            bit_depth = 8

    return Stream(
        codec_type=stream_data["codec_type"],
        codec_name=stream_data["codec_name"],
        language=language,
        channels=stream_data.get("channels", 0),
        bit_depth=bit_depth,
    )


def read_media_file(json_file_path: str) -> MediaFile:
    with open(json_file_path, encoding="utf-8") as file:
        data = json.load(file)

    file_name = Path(data["format"]["filename"]).name
    duration = round(float(data["format"]["duration"]))

    streams = []
    for entry in data["streams"]:
        streams.append(read_stream(entry))

    return MediaFile(file_name, duration, streams)
