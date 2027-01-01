import os
import shutil
import urllib.request
from http.client import HTTPException
from pathlib import Path
from urllib.parse import unquote, urlsplit
from zipfile import BadZipFile, ZipFile

from colors import Colors

BASE_DIR = Path(__file__).resolve().parent
MOVIES = BASE_DIR / "media" / "movies"


def download_movie(link: str) -> None:
    url = urlsplit(link)
    filename = unquote(url.path.split("/")[-1])
    folder_name, extension = os.path.splitext(filename)
    if url.scheme not in ("http", "https") or not url.netloc:
        raise ValueError("Kein gültiger HTTP-Link")
    if folder_name in ("", ".", "..") or any(c in filename for c in "/\\:"):
        raise ValueError("Ungültiger Dateiname")

    folder = MOVIES / folder_name
    is_zip = extension.lower() == ".zip"
    # Der Kurslink endet auf .mp4.zip. Der Film darin heisst gleich ohne .zip.
    movie = folder / (folder_name if is_zip else filename)
    if movie.is_file():
        print(f"Schon da: {movie.name}")
        return

    folder.mkdir(parents=True, exist_ok=True)
    download = folder / (filename + ".part")
    print(f"Lade: {filename}")
    urllib.request.urlretrieve(link, download)

    if is_zip:
        partial_movie = folder / (movie.name + ".part")
        with ZipFile(download) as archive:
            entry = next((n for n in archive.namelist() if Path(n).name == movie.name), None)
            if entry is None:
                raise ValueError(f"{movie.name} fehlt im ZIP")
            with archive.open(entry) as source, partial_movie.open("wb") as target:
                shutil.copyfileobj(source, target)
        partial_movie.replace(movie)
        download.unlink()
    else:
        download.replace(movie)


def main() -> None:
    with (BASE_DIR / "doc" / "downloads.txt").open(encoding="utf-8-sig") as file:
        for line in file:
            link = line.strip()
            if not link or link.startswith("#"):
                continue
            try:
                download_movie(link)
            except (OSError, ValueError, HTTPException, BadZipFile, RuntimeError) as error:
                print(f"{Colors.RED}Fehler bei {link}: {error}{Colors.END}")


if __name__ == "__main__":
    main()
