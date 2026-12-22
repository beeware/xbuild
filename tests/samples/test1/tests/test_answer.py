import pytest
import test1
from external import support


def test_simple_math():
    """Tests can be executed."""
    assert 1 + 1 == 2


def test_the_answer():
    """Tests can reference code in site-packages."""
    assert test1.answer() == 42


def test_external():
    """Tests can reference user code on the PYTHONPATH."""
    assert support.double(1) == 2


def test_external_excluded():
    """Only selected modules from external are copied to the testbed."""
    with pytest.raises(ImportError):
        from external import bad

        # Need to try and do *something* with the bad
        # module; if you don't, Ruff cleans it up.
        bad.does_not_exist()
