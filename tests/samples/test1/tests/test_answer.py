import support
import test1


def test_simple_math():
    """Tests can be executed."""
    assert 1 + 1 == 2


def test_the_answer():
    """Tests can reference code in site-packages."""
    assert test1.answer() == 42


def test_external():
    """Tests can reference user code on the PYTHONPATH."""
    assert support.double(1) == 2
