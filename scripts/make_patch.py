#!/usr/bin/env python3
"""
scripts/make_patch.py
=====================
Convenience script to create a new .patch file for a single modified file.

Workflow
--------
1. Run ``python scripts/build_patched.py --no-fetch`` (or the full build) so
   that  _build/treams_src/  contains the clean upstream source.

2. Copy the file you want to modify somewhere safe, then edit it in-place
   inside _build/treams_src/.

3. Run this script to produce a patch file in patches/:

       python scripts/make_patch.py src/treams/_special/sph.pyx \\
           --name 010-custom-sph

   This creates  patches/010-custom-sph.patch.

4. Restore the original (or just run make_patch.py again on a fresh build).

Naming convention
-----------------
Patches are applied in *lexicographic order*, so prefix them with a
three-digit number:

    000-fix-typo.patch
    010-custom-ufunc.patch
    020-override-lattice-sum.patch
"""

import argparse
import subprocess
import sys
from pathlib import Path

BUILD_DIR = Path("_build/treams_src")
PATCHES_DIR = Path("patches")


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("file",
                        help="Path of the modified file *relative to the repo root* "
                             "(e.g. src/treams/_special/sph.pyx)")
    parser.add_argument("--name", required=True,
                        help="Patch stem, e.g. '010-custom-sph'  →  patches/010-custom-sph.patch")
    parser.add_argument("--context", type=int, default=3,
                        help="Lines of context in the diff (default: 3)")
    args = parser.parse_args()

    rel_path = Path(args.file)
    original = BUILD_DIR / rel_path       # modified in place by the user
    patch_out = PATCHES_DIR / f"{args.name}.patch"

    if not original.exists():
        sys.exit(f"ERROR: {original} not found.\n"
                 "Have you run scripts/build_patched.py first?")

    PATCHES_DIR.mkdir(exist_ok=True)

    # Produce a unified diff using git so we get the a/ b/ prefix convention
    # that `patch -p1` expects.
    result = subprocess.run(
        ["git", "diff", "--no-index",
         f"-U{args.context}",
         f"a/{rel_path}",           # "original" label
         str(original)],            # modified file
        capture_output=True,
        text=True,
    )

    diff = result.stdout
    if not diff.strip():
        sys.exit("No differences found — the file may not have been modified.")

    # Fix the b/ path in the diff header so patch -p1 targets the right file
    diff = diff.replace(f"b/{str(original)}", f"b/{rel_path}")

    patch_out.write_text(diff)
    print(f"✓ Patch written to {patch_out}")
    print(f"  Apply with:  patch -p1 --directory _build/treams_src < {patch_out}")


if __name__ == "__main__":
    main()
