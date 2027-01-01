from models import ClientProfile

clients = [
    ClientProfile(
        name="Alter Fernseher",
        video_codecs={"h264"},
        audio_codecs={"aac", "ac3"},
        subtitle_codecs={"subrip"},
    ),
    
    # Beispiel für Chrome ohne HEVC-Unterstützung:
    ClientProfile(
        name="Browser",
        video_codecs={"h264"},
        audio_codecs={"aac"},
        subtitle_codecs={"subrip", "ass"},
    ),
]
