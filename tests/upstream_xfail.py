"""Pytest plugin marking upstream treams tests that intentionally fail on treaaams.

It is loaded by ``make test-upstream``. The marks are strict, so a listed test that starts passing fails the run and the
entry can be removed.
"""

import pytest

_INCGAMMA = (
    "incgamma's branch cut is rotated to pi/2 (BRANCH_CUT_INCGAMMA), so on the upper "
    "lip of the negative real axis it returns the continuation from below (#1)"
)

XFAIL = {
    "tests/unit/test_special.py::TestIncgamma::test_many": _INCGAMMA,
    "tests/unit/test_special.py::TestIncgamma::test_neg_negreal": _INCGAMMA,
}


def pytest_collection_modifyitems(config, items):
    for item in items:
        reason = XFAIL.get(item.nodeid)
        if reason is not None:
            item.add_marker(pytest.mark.xfail(reason=reason, strict=True))
