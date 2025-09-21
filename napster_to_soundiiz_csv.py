#!/usr/bin/env python3
"""
napster_to_soundiiz_csv.py

Convert a Napster exported playlist text file into a Soundiiz CSV file.
Columns: title,artist,album,isrc

Usage:
  python3 napster_to_soundiiz_csv.py [path-to-napster-playlist.txt]

If no path is supplied, the script will look for .txt files in the
current working directory and convert each one.
"""

from __future__ import annotations
import argparse
import csv
import re
from pathlib import Path

# ---------- Helpers ----------

def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig", errors="replace")

def sanitize_filename(name: str) -> str:
    return re.sub(r'[\\/*?:"<>|]+', "", name).strip() or "playlist"

def extract_playlist_name(lines: list[str]) -> str:
    for line in lines:
        s = line.strip()
        if not s:
            continue
        m = re.match(r"^Playlist:\s*(.+?)\s*$", s, flags=re.IGNORECASE)
        if m:
            return m.group(1)
        return s
    return "playlist"

def iter_blocks(text_after_header: str):
    body = text_after_header.replace("\r\n", "\n").replace("\r", "\n").strip("\n")
    for blk in re.split(r"\n\s*\n", body):
        b = blk.strip()
        if b:
            yield b

def parse_block(block: str) -> dict[str, str] | None:
    artist = title = album = None
    for line in block.splitlines():
        s = line.strip().replace("”", '"').replace("“", '"').replace("’", "'")
        key_val = s.split(":", 1)
        if len(key_val) != 2:
            continue
        key, val = key_val[0].strip().lower(), key_val[1].strip()
        if key == "artistname":
            artist = val
        elif key == "tracktitle":
            title = val
        elif key == "albumtitle":
            album = val
    if not any([artist, title, album]):
        return None
    return {"title": title or "", "artist": artist or "", "album": album or "", "isrc": ""}

def write_csv(rows: list[dict[str, str]], out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["title", "artist", "album", "isrc"])
        writer.writeheader()
        writer.writerows(rows)

def convert_file(path: Path):
    raw = read_text(path)
    lines = raw.splitlines()
    playlist_name = sanitize_filename(extract_playlist_name(lines))
    body = "\n".join(lines[1:]) if len(lines) > 1 else ""
    rows = []
    for blk in iter_blocks(body):
        rec = parse_block(blk)
        if rec:
            rows.append(rec)
    if not rows:
        print(f"No tracks found in {path}")
        return
    out_path = path.parent / f"{playlist_name}.csv"
    write_csv(rows, out_path)
    print(f"Created: {out_path}")

# ---------- Main ----------

def main():
    ap = argparse.ArgumentParser(description="Convert Napster playlist text to Soundiiz CSV.")
    ap.add_argument(
        "input",
        nargs="?",
        type=Path,
        help="Path to a Napster exported text file. Defaults to all .txt files in the current directory."
    )
    args = ap.parse_args()

    if args.input is None:
        cwd = Path.cwd()
        txt_files = list(cwd.glob("*.txt"))
        if not txt_files:
            print("No .txt files found in the current directory.")
            return
        for file in txt_files:
            convert_file(file)
    else:
        if not args.input.exists():
            ap.error(f"Input file not found: {args.input}")
        convert_file(args.input)

if __name__ == "__main__":
    main()

