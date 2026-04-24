"""
setup.py — required for Cython extension modules that use numpy.get_include().

This file is intentionally thin: all metadata lives in pyproject.toml.
The sole job here is to declare the Extension objects so that setuptools
(and therefore uv/pip) can compile the Cython sources.

HOW THIS FITS INTO THE BUILD WORKFLOW
--------------------------------------
The actual sources compiled here come from the *patched* treams->treaaams tree that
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
from setuptools.command.build_ext import build_ext
import warnings

# ---------------------------------------------------------------------------
# Locate the patched treams->treaaams source tree.
# ---------------------------------------------------------------------------
TREAMS_SRC = Path(os.environ.get("TREAMS_SRC", "_build/treams_src"))
treaaams_PKG = TREAMS_SRC / "src" / "treaaams"

print("hello from setup.py!")
if not treaaams_PKG.exists():
    warnings.warn(
        f"Patched treams->treaaams source not found at {treaaams_PKG}.\n"+
        "Run  `python scripts/build_patched.py`  first."
    )
    (TREAMS_SRC / "src").mkdir(parents=True, exist_ok=True)
    setup()
    exit(0)
print("Found patched treams->treaaams source at:", treaaams_PKG)

# https://cython.readthedocs.io/en/latest/src/userguide/source_files_and_compilation.html#distributing-cython-modules
def no_cythonize(extensions, **_ignore):
    """Add c and c++ code to source archive."""
    for extension in extensions:
        sources = []
        for sfile in extension.sources:
            path, ext = os.path.splitext(sfile)
            if ext in (".pyx", ".py"):
                if extension.language == "c++":
                    ext = ".cpp"
                else:
                    ext = ".c"
                sfile = path + ext
            sources.append(sfile)
        extension.sources[:] = sources
    return extensions


keys = {"include_dirs": [np.get_include()]}
compiler_directives = {"language_level": "3"}
if os.environ.get("CYTHON_COVERAGE", False):
    keys["define_macros"] = [("CYTHON_TRACE_NOGIL", "1")]
    compiler_directives["linetrace"] = True

extension_names = [
    "treaaams.coeffs",
    "treaaams.config",
    "treaaams.cw",
    "treaaams.pw",
    "treaaams.sw",
    "treaaams.lattice._dsum",
    "treaaams.lattice._esum",
    "treaaams.lattice._gufuncs",
    "treaaams.lattice._misc",
    "treaaams.lattice.cython_lattice",
    "treaaams.special._bessel",
    "treaaams.special._coord",
    "treaaams.special._gufuncs",
    "treaaams.special._integrals",
    "treaaams.special._misc",
    "treaaams.special._ufuncs",
    "treaaams.special._waves",
    "treaaams.special._wigner3j",
    "treaaams.special._wignerd",
    "treaaams.special.cython_special",
]
extensions = [
    Extension(name, [str(TREAMS_SRC / "src" / f"{name.replace('.', '/')}.pyx")], **keys)
    for name in extension_names
]

if cythonize is not None:
    try:
        extensions = cythonize(extensions, compiler_directives=compiler_directives)
    except ValueError:
        extensions = no_cythonize(extensions)
else:
    extensions = no_cythonize(extensions)

setup(ext_modules=extensions, cmdclass={"build_ext": build_ext})
