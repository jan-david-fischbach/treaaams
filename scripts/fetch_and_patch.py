#!/usr/bin/env python3
"""
scripts/build_patched.py
========================
Fetch the upstream treams source at a pinned version, apply all .patch files
from the patches/ directory in order, then drive a ``pip install`` (or editable
install) of *this* derivative package.

Usage
-----
    # Normal (compiled) install into the active venv / uv environment:
    python scripts/build_patched.py

    # Editable install (recommended for development):
    python scripts/build_patched.py --editable

    # Pin a different upstream version:
    # number after c specifies the patch version
    python scripts/build_patched.py --version 0.4.5c1 

    # Skip re-fetching if _build/ already exists (faster iteration):
    python scripts/build_patched.py --editable --no-fetch

Environment
-----------
The script exports ``TREAMS_SRC`` before invoking pip so that setup.py can
locate the patched source tree.
"""

import argparse
import os
import shutil
import subprocess
import sys
import tarfile
import urllib.request
from pathlib import Path

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
REPO = "https://github.com/tfp-photonics/treams"
DEFAULT_VERSION = "0.4.6c5"          # ← bump when you want to track a new release
BUILD_DIR = Path("_build")
PATCHES_DIR = Path("patches")

ORIGINAL_NAME = 'treams'
REPLACE_BY = 'treaaams'

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def run(cmd: list[str], **kw):
    """Run a subprocess, raise on failure."""
    print(f"  $ {' '.join(str(c) for c in cmd)}")
    subprocess.run(cmd, check=True, **kw)

def rename_pkg(dir) -> None:
    paths = list(dir.rglob("*"))

    for path in paths:
        if path.is_file():
            try:
                text = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            new_text = text.replace(ORIGINAL_NAME, REPLACE_BY)
            if new_text != text:
                path.write_text(new_text, encoding="utf-8")

    for path in sorted(paths, key=lambda p: len(p.relative_to(dir).parts), reverse=True):
        if ORIGINAL_NAME in path.name:
            path.rename(path.with_name(path.name.replace(ORIGINAL_NAME, REPLACE_BY)))

def fetch_source(version: str) -> Path:
    treams_version = version.split("c")[0]
    """Download the upstream tarball and extract it into _build/treams_src."""
    tarball_url = f"{REPO}/archive/refs/tags/v{treams_version}.tar.gz"
    dest_dir = BUILD_DIR / "treams_src"

    if dest_dir.exists():
        print(f"[fetch] Removing old source tree at {dest_dir}")
        shutil.rmtree(dest_dir)

    tarball_path = BUILD_DIR / f"treams-{treams_version}.tar.gz"
    BUILD_DIR.mkdir(parents=True, exist_ok=True)

    print(f"[fetch] Downloading treams {treams_version} from GitHub …")
    urllib.request.urlretrieve(tarball_url, tarball_path)

    print(f"[fetch] Extracting to {dest_dir} …")
    with tarfile.open(tarball_path) as tf:
        # The top-level dir inside the tarball is "treams-<treams_version>/"
        members = tf.getmembers()
        prefix = members[0].name.split("/")[0] + "/"
        for member in members:
            member.name = member.name.removeprefix(prefix)
            if member.name:
                tf.extract(member, dest_dir)

    tarball_path.unlink()   # clean up the archive
    print(f"[fetch] Source ready at {dest_dir}")
    return dest_dir


def apply_patches(src_dir: Path):
    """Apply every .patch file in patches/ in lexicographic order."""
    patches = sorted(PATCHES_DIR.glob("*.patch"))
    if not patches:
        print("[patch] No patch files found in patches/ — skipping.")
        return

    print(f"[patch] Applying {len(patches)} patch(es) …")
    for patch in patches:
        print(f"  Applying {patch.name} …")
        # -p1 strips the leading a/ b/ that git diff adds
        run(["patch", "-p1", "--directory", str(src_dir), "--input",
             str(patch.resolve())])
    print("[patch] All patches applied successfully.")


def install():
    """Install the derivative package with pip, pointing setup.py at src_dir."""

    print("[install] Building and installing …")
    run(["uv", "sync", "--reinstall"])

def build():
    """Install the derivative package with pip, pointing setup.py at src_dir."""

    print("[install] Building and installing …")
    run(["uv", "build"])


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--version", default=DEFAULT_VERSION,
                        help="Upstream treams version tag (default: %(default)s)")
    parser.add_argument("--install", "-i", action="store_true",
                        help="Install the patched package")
    parser.add_argument("--build", "-b", action="store_true",
                        help="Build wheels")
    parser.add_argument("--no-fetch", action="store_true",
                        help="Skip downloading; reuse existing _build/treams_src/")
    args = parser.parse_args()

    src_dir = BUILD_DIR / "treams_src"

    if args.no_fetch:
        if not src_dir.exists():
            sys.exit(f"ERROR: --no-fetch requested but {src_dir} does not exist.\n"
                     "Run without --no-fetch first.")
        print(f"[fetch] Skipping fetch, using existing {src_dir}")
    else:
        src_dir = fetch_source(args.version)

    rename_pkg(src_dir)
    apply_patches(src_dir)
    print("\n✓ Done.  Patches Applied.")

    if args.install:
        install()
        print("\n✓ Done.  Your derivative package is installed.")
    
    if args.build:
        build()
        print("\n✓ Done.  Wheels have been build.")


if __name__ == "__main__":
    main()
