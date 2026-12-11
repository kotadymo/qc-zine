"""Validate the images and manifests from a single full graph generation."""

import argparse
from collections import Counter
import csv
from pathlib import Path
import re

from PIL import Image

from generate_all_qc_graphs import FIG_RE, REGISTRY, ROOT, SVG_RE, URL, caption


def read_manifest(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def check(directory, width):
    posts = sorted((ROOT / "blog" / "posts").glob("*.html"))
    expected = {}
    for post in posts:
        episode = int(post.name[:3])
        fragments = [part for part in FIG_RE.findall(post.read_text(encoding="utf-8"))
                     if SVG_RE.search(part)]
        for index, fragment in enumerate(fragments, 1):
            expected[episode, index] = caption(fragment)
        for key in REGISTRY:
            if key[0] == episode:
                expected.setdefault(key, "")

    figures = read_manifest(directory / "figure-manifest.csv")
    coverage = read_manifest(directory / "episode-coverage.csv")
    files = set()
    keys = set()
    counts = Counter()
    for row in figures:
        episode, index = int(row["episode"]), int(row["figure"])
        key = (episode, index)
        name = f"qc-{episode:03d}-{index:02d}.png"
        if key in keys or key not in expected:
            raise ValueError(f"Unexpected or duplicate figure {key}")
        if row["filename"] != name or row["url"] != URL+name:
            raise ValueError(f"Wrong filename or URL in {key}")
        if row["original_caption"] != expected[key]:
            raise ValueError(f"Manifest caption differs from article for {name}")
        if row["article"] != posts[episode-1].name:
            raise ValueError(f"Article filename differs for {name}")
        with Image.open(directory / name) as image:
            if image.format != "PNG" or image.width != width or image.height <= 0:
                raise ValueError(f"Wrong image format or dimensions in {name}")
            image.verify()
        with Image.open(directory / name) as image:
            low, high = image.convert("L").getextrema()
            if low == high:
                raise ValueError(f"Blank image {name}")
        files.add(name)
        keys.add(key)
        counts[episode] += 1

    if keys != set(expected):
        raise ValueError(f"Missing figures: {sorted(set(expected)-keys)}")
    on_disk = {path.name for path in directory.iterdir()
               if path.is_file() and re.fullmatch(r"qc-\d{3}-\d{2}\.png", path.name)}
    if on_disk != files:
        raise ValueError(f"Unlisted images: {sorted(on_disk-files)}")
    if [int(row["episode"]) for row in coverage] != list(range(1, 71)):
        raise ValueError("Expected one manifest row per episode 001–070")
    for row, post in zip(coverage, posts, strict=True):
        if row["article"] != post.name or int(row["png_count"]) != counts[int(row["episode"])]:
            raise ValueError(f"Incorrect episode coverage entry for {post.name}")
    print(f"PASS: {len(files)} PNG files and manifest mappings; {len(coverage)} episodes")
    print("Figure content, arrow direction, clipping, and label overlap require visual review.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="Output from an unfiltered graph generation")
    parser.add_argument("--width", type=int, default=1200)
    args = parser.parse_args()
    try:
        check(args.directory, args.width)
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(1, f"ERROR: {exc}\n")


if __name__ == "__main__":
    main()
