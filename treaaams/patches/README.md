This directory holds unified diff patches that are applied (in lexicographic
order) to the upstream treams source before compilation.

NAMING CONVENTION
-----------------
Prefix each patch with a zero-padded three-digit number so ordering is explicit:

    000-fix-something.patch
    010-override-ufunc.patch
    020-custom-lattice.patch

HOW TO CREATE A PATCH
---------------------
Option A — using the helper script (recommended):

    # 1. Fetch a clean source tree
    python scripts/build_patched.py --no-fetch   # or full fetch

    # 2. Edit the file you want to change inside _build/treams_src/
    $EDITOR _build/treams_src/src/treams/_special/sph.pyx

    # 3. Generate the patch
    python scripts/make_patch.py src/treams/_special/sph.pyx \
        --name 010-custom-sph

Option B — manually with diff:

    diff -u original_file modified_file > patches/010-my-change.patch

    Make sure the patch header paths use the  a/  b/  prefix convention so
    that  patch -p1  resolves them correctly relative to the treams source root.

HOW TO TEST A PATCH IN ISOLATION
---------------------------------
    patch -p1 --dry-run --directory _build/treams_src < patches/010-my-change.patch

EXAMPLE PATCH
-------------
Below is what a minimal patch changing a function in a .pyx file looks like:

--- a/src/treams/_special/sph.pyx
+++ b/src/treams/_special/sph.pyx
@@ -42,7 +42,7 @@ cdef double my_func(double x) nogil:
-    return x * x
+    return x * x + 1.0   # custom override
