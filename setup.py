"""
setup.py — required for Cython extension modules that use numpy.get_include().

This file is intentionally thin: all metadata lives in pyproject.toml.
The sole job here is to declare the Extension objects so that setuptools
(and therefore uv/pip) can compile the Cython sources.

HOW THIS FITS INTO THE BUILD WORKFLOW
--------------------------------------
The actual sources compiled here come from the *patched* treams tree that
`scripts/build_patched.py` checks out and patches into `_build/treams_src/`.
The TREAMS_SRC env-var (set by that script) points setuptools here so that
the .pyx files are resolved correctly.

For a normal ``pip install -e .`` or ``uv pip install -e .`` you first run
``python scripts/build_patched.py`` which sets up _build/ and then calls
``pip install -e .`` itself.  You do NOT call setup.py directly.
"""

import os
from pathlib import Path

import numpy as np
from Cython.Build import cythonize
from setuptools import Extension, setup
import warnings

# ---------------------------------------------------------------------------
# Locate the patched treams source tree.
# ---------------------------------------------------------------------------
TREAMS_SRC = Path(os.environ.get("TREAMS_SRC", "_build/treams_src"))
TREAMS_PKG = TREAMS_SRC / "src" / "treams"

print("hello from setup.py!")
if not TREAMS_PKG.exists():
    warnings.warn(
        f"Patched treams source not found at {TREAMS_PKG}.\n"+
        "Run  `python scripts/build_patched.py`  first."
    )

# ---------------------------------------------------------------------------
# Discover all .pyx files that belong to treams' compiled extensions.
# We replicate them under the *creams* namespace.
# ---------------------------------------------------------------------------
def make_extensions():
    exts = []
    include_dirs = [np.get_include(), str(TREAMS_PKG)]

    for pyx in sorted(TREAMS_PKG.rglob("*.pyx")):
        # Keep the sub-package path relative to TREAMS_PKG
        rel = pyx.relative_to(TREAMS_PKG.parent)          # e.g. treams/_special/sph.pyx
        # Rename top-level package from "treams" → "creams"
        parts = list(rel.parts)
        parts[0] = "creams"
        module_name = ".".join(parts).removesuffix(".pyx")

        exts.append(
            Extension(
                name=module_name,
                sources=[str(pyx)],
                include_dirs=include_dirs,
                # Uncomment if treams uses NumPy's C API directly:
                # define_macros=[("NPY_NO_DEPRECATED_API", "NPY_1_7_API_VERSION")],
            )
        )
    return exts


setup(
    ext_modules=cythonize(
        make_extensions(),
        compiler_directives={
            "language_level": "3",
            "boundscheck": False,
            "wraparound": False,
        },
        include_path=[str(TREAMS_PKG)],
    ),
)
