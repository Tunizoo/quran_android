# -*- coding: utf-8 -*-
"""
Checks, over the whole mushaf, that the words set again in the text font sit on the line.

Every page is rendered the way gen_mushaf.py does (words only, black on white) and compared with
the page image: the baseline of a line of Arabic text is the row with the most ink (the strokes
that join the letters), so for every line, and for every word wide enough to tell, the row of the
ink peak in the rendering is compared with the row of the ink peak in the page image.

    python -X utf8 tools/print/audit_baselines.py --pages <dir with page001.png…> --fonts <dir with Amiri>
        [--from 1 --to 604] [--work <dir>] [--out audit.json]

Prints the distribution of the differences and the lines / words that are off; --out keeps the
measurements of every line and word.

The peak of the page image is looked for within 10 rows of the peak of the rendering, and the peak
of a word within 10 rows of the peak of its line.
"""
import argparse
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_mushaf as g  # noqa: E402

CHUNK = 4          # pages per screenshot
MIN_WORD_W = 70    # narrower words have no baseline stroke to speak of
CSS = (".hdr,.foot,.ftr{display:none} body{margin:0} "
       ".page{height:%dpx;display:block;overflow:visible;page-break-after:auto;break-after:auto} "
       ".mushaf{width:%dpx;height:%dpx;border:0;border-radius:0;display:block} "
       ".mushaf image,.mushaf g:not(.words){display:none} .mushaf>rect{fill:#fff}"
       % (g.PAGE_H, g.PAGE_W, g.PAGE_H))
# the page script records where it put every word
JS_HOOK = "      d.t.setAttribute('x', left.toFixed(1));\n"
JS_ADD = JS_HOOK + "      d.t.dataset.px = left.toFixed(1); d.t.dataset.pw = L.toFixed(1);\n"


def peak_row(profile, around=None, window=10):
    """
    Row of the ink peak of a row profile: the centre of the rows near the maximum. With `around`,
    the maximum is looked for within `window` rows of it (the frame of a sura header next to a line
    has more ink than the line).
    """
    lo, hi = 0, len(profile)
    if around is not None:
        lo, hi = max(0, int(around) - window), min(len(profile), int(around) + window + 1)
    if hi <= lo:
        return None, 0.0
    centre = lo + int(profile[lo:hi].argmax())
    top = profile[centre]
    if top <= 0:
        return None, 0.0
    rows = np.nonzero(profile >= 0.8 * top)[0]
    # keep the run of rows around the maximum (another stroke may reach 80 % elsewhere)
    near = rows[np.abs(rows - centre) <= 6]
    weights = profile[near]
    sharp = float(top / max(profile.mean(), 1e-6))
    return float((near * weights).sum() / weights.sum()), sharp


def render(pages, data, images, fonts, work):
    assert JS_HOOK in g.JS
    html = g.build_html(data, pages, images, fonts, False, False)
    html = html.replace(JS_HOOK, JS_ADD, 1).replace("</style>", CSS + "</style>", 1)
    base = os.path.join(work, f"audit{pages[0]:03d}")
    with open(base + ".html", "w", encoding="utf-8") as f:
        f.write(html)
    url = "file:///" + (base + ".html").replace(os.sep, "/")
    common = [g.CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--virtual-time-budget=30000",
              f"--user-data-dir={base}.profile"]
    subprocess.run(common + [f"--window-size={g.PAGE_W},{g.PAGE_H * len(pages)}", f"--screenshot={base}.png", url],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    dom = subprocess.run(common + ["--dump-dom", url], capture_output=True).stdout.decode("utf-8", "replace")
    return base + ".png", dom


def placements(dom, count):
    """Per page: [(x, width, y)] of the words in document order (the visible layer of each word)."""
    result = []
    for svg in re.findall(r'<svg class="mushaf".*?</svg>', dom, re.S)[:count]:
        words = []
        for tag in re.findall(r"<text ([^>]*)>", svg):
            if 'class="top"' in tag or "data-px" not in tag:
                continue
            get = lambda name: float(re.search(name + r'="([-\d.]+)"', tag).group(1))  # noqa: E731
            words.append((get("data-px"), get("data-pw"), get(" y"), int(get("data-ln")), get("font-size")))
        result.append(words)
    return result


def audit_chunk(pages, data, images, fonts, work):
    png, dom = render(pages, data, images, fonts, work)
    shot = np.asarray(Image.open(png).convert("RGB"))
    ink_new_all = (shot.min(axis=2) < 200)
    placed = placements(dom, len(pages))
    out = []
    for index, page in enumerate(pages):
        ink_new = ink_new_all[index * g.PAGE_H:(index + 1) * g.PAGE_H]
        original = Image.open(os.path.join(images, f"page{page:03d}.png")).convert("RGBA")
        ink_old = np.asarray(original)[:, :, 3] > 128
        # the same words, in the same order, as render_page
        entries = []
        for s, a, p, line, x1, y1, x2, y2 in data.page_glyphs(page):
            if x2 - x1 < 20 or y2 - y1 < 40:
                continue
            word = data.word(s, a, p)
            if word is not None:
                entries.append(dict(key=(s, a, p), line=line, x1=x1, y1=y1, x2=x2, y2=y2, text=word[0]))
        words = placed[index] if index < len(placed) else []
        if len(words) != len(entries):
            out.append(dict(page=page, error=f"{len(entries)} words, {len(words)} placed"))
            continue
        lines = {}
        for e, (px, pw, base, ln, size) in zip(entries, words):
            assert ln == e["line"], (page, e["key"])
            e.update(px=px, pw=pw, base=base, size=size)
            lines.setdefault(e["line"], []).append(e)
        for line, es in sorted(lines.items()):
            top = max(0, min(e["y1"] for e in es) - 12)
            bottom = min(g.PAGE_H, max(e["y2"] for e in es) + 12)
            old = np.zeros(bottom - top)
            new = np.zeros(bottom - top)
            for e in es:
                old += ink_old[top:bottom, e["x1"]:e["x2"]].sum(axis=1)
                a, b = max(0, int(e["px"])), min(g.PAGE_W, int(e["px"] + e["pw"]) + 1)
                new += ink_new[top:bottom, a:b].sum(axis=1)
            new_row, new_sharp = peak_row(new)
            old_row, old_sharp = peak_row(old, new_row)
            record = dict(page=page, line=line, words=len(es), base=es[0]["base"], size=es[0]["size"],
                          old=None if old_row is None else old_row + top,
                          new=None if new_row is None else new_row + top,
                          sharp=min(old_sharp, new_sharp), items=[])
            for e in es:
                if e["x2"] - e["x1"] < MIN_WORD_W or e["pw"] < MIN_WORD_W:
                    continue
                a, b = max(0, int(e["px"])), min(g.PAGE_W, int(e["px"] + e["pw"]) + 1)
                w_new, s_new = peak_row(ink_new[top:bottom, a:b].sum(axis=1).astype(float), new_row)
                w_old, s_old = peak_row(ink_old[top:bottom, e["x1"]:e["x2"]].sum(axis=1).astype(float), old_row)
                if w_old is None or w_new is None:
                    continue
                record["items"].append(dict(key="%d:%d:%d" % e["key"], text=e["text"], old=w_old + top, new=w_new + top,
                                            sharp=min(s_old, s_new)))
            out.append(record)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", required=True)
    ap.add_argument("--fonts", required=True)
    ap.add_argument("--from", dest="start", type=int, default=1)
    ap.add_argument("--to", dest="end", type=int, default=604)
    ap.add_argument("--work", default=os.path.join(HERE, "build", "audit"))
    ap.add_argument("--out")
    ap.add_argument("--jobs", type=int, default=4)
    args = ap.parse_args()
    os.makedirs(args.work, exist_ok=True)
    images, fonts = os.path.abspath(args.pages), os.path.abspath(args.fonts)
    pages = list(range(args.start, args.end + 1))
    chunks = [pages[i:i + CHUNK] for i in range(0, len(pages), CHUNK)]

    def run(chunk):
        return audit_chunk(chunk, g.Data(None), images, fonts, args.work)

    records = []
    with ThreadPoolExecutor(args.jobs) as pool:
        for done, result in enumerate(pool.map(run, chunks), 1):
            records.extend(result)
            if done % 10 == 0:
                print(f"{done}/{len(chunks)} chunks", flush=True)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(records, f, ensure_ascii=False)

    errors = [r for r in records if "error" in r]
    lines = [r for r in records if "error" not in r and r["old"] is not None and r["new"] is not None]
    diffs = np.array([r["new"] - r["old"] for r in lines])
    print(f"pages {args.start}-{args.end}: {len(lines)} lines, {len(errors)} pages not measured")
    for r in errors:
        print("  page", r["page"], r["error"])
    if len(diffs):
        print("line baseline, rendering minus page image (px of %d; negative = text too high):" % g.PAGE_W)
        print("  median %.1f  mean %.1f  5%% %.1f  95%% %.1f  min %.1f  max %.1f"
              % (np.median(diffs), diffs.mean(), np.percentile(diffs, 5), np.percentile(diffs, 95), diffs.min(), diffs.max()))
        for limit in (2, 3, 4, 6, 8):
            print(f"  |difference| > {limit}: {(np.abs(diffs) > limit).sum()} lines")
        stroke = np.array([(r["base"] - r["new"]) / r["size"] for r in lines])
        print("  ink peak above the font baseline (em): median %.4f  5%% %.4f  95%% %.4f"
              % (np.median(stroke), np.percentile(stroke, 5), np.percentile(stroke, 95)))
        worst = sorted(lines, key=lambda r: -abs(r["new"] - r["old"]))[:25]
        for r in worst:
            print("  page %d line %d (%d words): %+.1f" % (r["page"], r["line"], r["words"], r["new"] - r["old"]))
    items = [(r, i) for r in lines for i in r["items"]]
    if items:
        # a word against its own line: is it higher or lower in the rendering than it was on the page?
        rel = np.array([(i["new"] - r["new"]) - (i["old"] - r["old"]) for r, i in items])
        print(f"{len(items)} words at least {MIN_WORD_W} px wide, word against its line, rendering minus page image:")
        print("  median %.1f  5%% %.1f  95%% %.1f" % (np.median(rel), np.percentile(rel, 5), np.percentile(rel, 95)))
        for limit in (4, 6, 8, 12):
            print(f"  raised by more than {limit}: {(rel < -limit).sum()}   lowered by more than {limit}: {(rel > limit).sum()}")
        order = np.argsort(rel)
        for name, picks in (("most raised", order[:15]), ("most lowered", order[::-1][:15])):
            print("  " + name + ": " + "  ".join("%s %s %+.0f" % (items[k][1]["key"], items[k][1]["text"], rel[k]) for k in picks))


if __name__ == "__main__":
    main()
