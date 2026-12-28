# -*- coding: utf-8 -*-
"""
Checks the reciters of MadaniQaris.kt against the audio servers.

For every reciter of the list:
- gapped (one file per ayah): the first and the last ayah of the Quran are there;
- gapless (one file per sura): the timing database is there and holds the 114 suras, and for a few
  short suras the recording fits the timings: the last ayah starts a few seconds before the
  recording ends, and the end of the timings (the end marker, or the end of the last word), when
  the database has one, is not after it.

    python -X utf8 tools/audio/check_reciters.py [--work <dir>] [--suras 108 112] [--jobs 8]

Needs curl. Downloads about 150 MB into the work directory (kept, so a second run is quick).
A reciter marked CHECK is not necessarily wrong (a mujawwad recitation that repeats ayat, a
commentary after the last ayah): listen to it.
"""
import argparse
import os
import re
import sqlite3
import subprocess
import zipfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SOURCE = os.path.join(ROOT, "pages", "madani", "src", "main", "java", "com", "quran", "data", "page", "provider",
                      "madani", "MadaniQaris.kt")
PROVIDER = os.path.join(os.path.dirname(SOURCE), "MadaniPageProvider.kt")

BITRATES = {  # layer III: MPEG 1, MPEG 2 and 2.5
    3: [0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320],
    2: [0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160],
}
RATES = {3: [44100, 48000, 32000], 2: [22050, 24000, 16000], 0: [11025, 12000, 8000]}


def reciters():
    """[(id, name, url, path, db or None)] as written in MadaniQaris.kt."""
    source = open(SOURCE, encoding="utf-8").read()
    constants = {}
    for name, value in re.findall(r'private const val (\w+) = (.+)', source):
        text = ""
        for part in value.split("+"):
            part = part.strip()
            text += part[1:-1] if part.startswith('"') else constants[part]
        constants[name] = text
    body = source[source.index("val all"):]
    result = []
    for kind, args in re.findall(r"\b(gapless|gapped)\(\s*(.*?)\s*\),?\n", body, re.S):
        parts = [p.strip() for p in re.split(r",\s*", args.replace("\n", " "))]
        qid, name = int(parts[0]), parts[1].replace("R.string.", "")
        if kind == "gapless":
            constant, tail = [p.strip() for p in parts[2].split("+")]
            url, path = constants[constant] + tail.strip('"'), parts[3].strip('"')
            db = path
            for extra in parts[4:]:
                db = re.match(r'db = "(.*)"', extra).group(1)
            result.append((qid, name, url, path, db))
        else:
            result.append((qid, name, constants["EVERY_AYAH"] + parts[2].strip('"') + "/", parts[3].strip('"'), None))
    return result


def databases_url():
    source = open(PROVIDER, encoding="utf-8").read()
    return re.search(r'baseUrl = "(.*?)"', source).group(1) + "/databases/audio/"


def fetch(url, path):
    if not os.path.exists(path) or os.path.getsize(path) == 0:
        command = ["curl", "-s", "-L", "-f", "-m", "300", "-A", "curl", "-o", path, url]
        if os.name == "nt":
            command.insert(1, "--ssl-no-revoke")
        subprocess.run(command)
    return os.path.exists(path) and os.path.getsize(path) > 0


def mp3_seconds(path):
    """Length of an mp3 file, by walking its frames."""
    data = open(path, "rb").read()
    pos = 0
    if data[:3] == b"ID3":
        pos = 10 + (((data[6] & 0x7F) << 21) | ((data[7] & 0x7F) << 14) | ((data[8] & 0x7F) << 7) | (data[9] & 0x7F))
    end = len(data) - (128 if data[-128:-125] == b"TAG" else 0)
    seconds, frames = 0.0, 0
    while pos + 4 <= end:
        b1, b2, b3 = data[pos], data[pos + 1], data[pos + 2]
        version, layer = (b2 >> 3) & 3, (b2 >> 1) & 3   # 3 = MPEG 1, 2 = MPEG 2, 0 = MPEG 2.5; 1 = layer III
        bitrate, rate = (b3 >> 4) & 0xF, (b3 >> 2) & 3
        if b1 != 0xFF or (b2 & 0xE0) != 0xE0 or version == 1 or layer != 1 or bitrate in (0, 15) or rate == 3:
            pos += 1
            continue
        samples = 1152 if version == 3 else 576
        length = (samples // 8) * BITRATES[3 if version == 3 else 2][bitrate] * 1000 // RATES[version][rate] + ((b3 >> 1) & 1)
        if length < 24:
            pos += 1
            continue
        seconds += samples / RATES[version][rate]
        frames += 1
        pos += length
    return seconds if frames > 10 else None


def check(reciter, work, suras, db_root):
    qid, name, url, path, db = reciter
    if db is None:
        for ayah in ("001001", "114006"):
            if not fetch(url + ayah + ".mp3", os.path.join(work, "%d_%s.mp3" % (qid, ayah))):
                return "MISSING", "%s.mp3" % ayah
        return "ok", "gapped"
    archive = os.path.join(work, db + ".zip")
    if not fetch(db_root + db + ".zip", archive):
        return "MISSING", "database %s" % db
    with zipfile.ZipFile(archive) as z:
        if db + ".db" not in z.namelist():
            return "MISSING", "%s.db in %s" % (db, z.namelist())
        with open(os.path.join(work, db + ".db"), "wb") as f:
            f.write(z.read(db + ".db"))
    con = sqlite3.connect(os.path.join(work, db + ".db"))
    try:
        columns = [r[1] for r in con.execute("pragma table_info(timings)")]
        count = con.execute("select count(distinct sura) from timings").fetchone()[0]
        if count != 114:
            return "CHECK", "timings of %d suras" % count
        verdict, notes = "ok", []
        for sura in suras:
            audio = os.path.join(work, "%d_%03d.mp3" % (qid, sura))
            if not fetch(url + "%03d.mp3" % sura, audio):
                return "MISSING", "%03d.mp3" % sura
            seconds = mp3_seconds(audio)
            if seconds is None:
                return "CHECK", "%03d.mp3 is not an mp3 file" % sura
            rows = con.execute("select * from timings where sura = ? order by ayah", (sura,)).fetchall()
            ayat = [r for r in rows if r[1] < 999]
            marker = [float(r[2]) / 1000 for r in rows if r[1] == 999]
            end = marker[0] if marker else None
            if end is None and "words" in columns and ayat[-1][3]:
                end = float(ayat[-1][3].split(",")[-1].split(":")[2]) / 1000
            after_start = seconds - float(ayat[-1][2]) / 1000
            note = "%d: %.1f s, last ayah %.1f s before the end" % (sura, seconds, after_start)
            if end is not None:
                note += ", timings end %.1f s before it" % (seconds - end)
                if not -0.6 <= seconds - end <= 12:
                    verdict = "CHECK"
            if not 1.5 <= after_start <= 14:
                verdict = "CHECK"
            notes.append(note)
        return verdict, "; ".join(notes)
    finally:
        con.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", default=os.path.join(HERE, "build"))
    ap.add_argument("--suras", type=int, nargs="+", default=[108, 112])
    ap.add_argument("--jobs", type=int, default=8)
    args = ap.parse_args()
    os.makedirs(args.work, exist_ok=True)
    everyone = reciters()
    ids, paths = [r[0] for r in everyone], [r[3] for r in everyone]
    assert len(set(ids)) == len(ids), "an id is used twice"
    assert len(set(paths)) == len(paths), "a path is used twice"
    db_root = databases_url()
    counts = {}
    with ThreadPoolExecutor(args.jobs) as pool:
        results = pool.map(lambda r: check(r, args.work, args.suras, db_root), everyone)
        for reciter, (verdict, note) in zip(everyone, results):
            counts[verdict] = counts.get(verdict, 0) + 1
            print("%-7s %2d %-34s %s" % (verdict, reciter[0], reciter[1], note), flush=True)
    print(len(everyone), "reciters:", ", ".join("%d %s" % (n, v) for v, n in sorted(counts.items())))


if __name__ == "__main__":
    main()
