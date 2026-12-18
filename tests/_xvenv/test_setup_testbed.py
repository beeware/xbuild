from pathlib import Path
from unittest.mock import Mock

import pytest

from xvenv.convert import CrossVenvConfig


@pytest.fixture
def mock_config(tmp_path):
    config = CrossVenvConfig(
        platform="android",
        arch=None,
        build_details_path=None,
        sysconfigdata_path=None,
        cache_path=None,
    )
    config.platform_module = Mock()
    config.platform_module.setup_testbed = Mock(return_value=tmp_path / "src")
    return config


def test_source_dir(monkeypatch, mock_config, tmp_path):
    """A package of source code can be injected"""
    monkeypatch.chdir(tmp_path)
    (tmp_path / "package").mkdir()
    (tmp_path / "package/source1.py").write_text("pass")
    (tmp_path / "package/source2.py").write_text("...")

    mock_config.setup_testbed(
        work_path=tmp_path / "work",
        src_paths=[Path("package")],
    )

    assert (tmp_path / "src/package/source1.py").is_file()
    assert (tmp_path / "src/package/source1.py").read_text() == "pass"
    assert (tmp_path / "src/package/source2.py").is_file()
    assert (tmp_path / "src/package/source2.py").read_text() == "..."


def test_deep_source(monkeypatch, mock_config, tmp_path):
    """A package of source code at a deep path can be injected"""
    monkeypatch.chdir(tmp_path)
    (tmp_path / "deep/package").mkdir(parents=True)
    (tmp_path / "deep/package/source1.py").write_text("pass")
    (tmp_path / "deep/package/source2.py").write_text("...")

    mock_config.setup_testbed(
        work_path=tmp_path / "work",
        src_paths=[Path("deep/package")],
    )

    assert (tmp_path / "src/deep/package/source1.py").is_file()
    assert (tmp_path / "src/deep/package/source1.py").read_text() == "pass"
    assert (tmp_path / "src/deep/package/source2.py").is_file()
    assert (tmp_path / "src/deep/package/source2.py").read_text() == "..."


def test_source_file(monkeypatch, mock_config, tmp_path):
    """A single file in the root path will be copied to the source path."""
    monkeypatch.chdir(tmp_path)
    (tmp_path / "source.py").write_text("pass")

    mock_config.setup_testbed(
        work_path=tmp_path / "work",
        src_paths=[Path("source.py")],
    )

    assert (tmp_path / "src/source.py").is_file()
    assert (tmp_path / "src/source.py").read_text() == "pass"


def test_deep_source_file(monkeypatch, mock_config, tmp_path):
    """A single file in the root path will be copied to the source path."""
    monkeypatch.chdir(tmp_path)
    (tmp_path / "deep").mkdir()
    (tmp_path / "deep/source.py").write_text("pass")
    (tmp_path / "deep/bad.py").write_text("...")

    mock_config.setup_testbed(
        work_path=tmp_path / "work",
        src_paths=[Path("deep/source.py")],
    )

    assert (tmp_path / "src/deep/source.py").is_file()
    assert (tmp_path / "src/deep/source.py").read_text() == "pass"
    assert not (tmp_path / "src/deep/bad.py").is_file()
