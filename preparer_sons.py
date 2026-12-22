"""Prépare une série publique et garde la correspondance avec les originaux."""
import argparse
import csv
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import uuid

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "sons"


def natural(path):
    return [int(x) if x.isdecimal() else x for x in re.split(r"(\d+)", path.name.lower())]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dossier", type=Path)
    args = parser.parse_args()
    source = args.dossier.resolve()
    if not source.is_dir() or source.is_relative_to(ROOT):
        parser.error("Choisissez un dossier existant hors du site pour protéger les réponses.")
    files = sorted((p for p in source.iterdir() if p.is_file() and
                    p.suffix.lower() in {".mp3", ".wav", ".m4a", ".aac", ".ogg"}), key=natural)
    if not files:
        parser.error("Aucun fichier audio compatible.")
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        from imageio_ffmpeg import get_ffmpeg_exe
        ffmpeg = get_ffmpeg_exe()
    names = [f"{i:02}.mp3" for i in range(1, len(files) + 1)]
    version = uuid.uuid4().hex
    with tempfile.TemporaryDirectory(dir=ROOT) as folder:
        stage = Path(folder)
        for src, name in zip(files, names):
            subprocess.run([ffmpeg, "-nostdin", "-loglevel", "error", "-i", str(src),
                            "-map", "0:a:0", "-map_metadata", "-1", "-map_chapters", "-1",
                            "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "44100",
                            "-ac", "2", "-c:a", "libmp3lame", "-b:a", "160k",
                            "-id3v2_version", "0", "-write_id3v1", "0", str(stage / name)],
                           check=True)
        key = source / f"correspondance-{version[:8]}.csv"
        with key.open("x", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream, delimiter=";")
            writer.writerow(["Numéro", "Fichier original"])
            writer.writerows((Path(n).stem, p.name) for n, p in zip(names, files))
        OUT.mkdir(exist_ok=True)
        for name in names:
            (stage / name).replace(OUT / name)
        for old in OUT.glob("*.mp3"):
            if old.stem.isdecimal() and old.name not in names:
                old.unlink()
        manifest = stage / "sons.json"
        manifest.write_text(json.dumps(dict(version=version, sons=names), indent=2), encoding="utf8")
        manifest.replace(ROOT / manifest.name)
    print(f"{len(names)} extraits. Correspondance privée dans {key}")


if __name__ == "__main__":
    main()
