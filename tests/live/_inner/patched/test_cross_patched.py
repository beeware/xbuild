"""Verifies the cross-platform metadata patched into a converted xvenv
cross-venv, by running *inside* that cross-venv's own interpreter.

Run via: <cross-venv>/bin/python -m pytest tests/live/_inner/patched
Requires: XBUILD_EXPECTED_VALUES_PATH env var pointing at the TOML file
for the running Python's minor version (see tests/live/expected_values/).
"""

import os
import platform
import subprocess
import sys
import sysconfig
import tomllib
from pathlib import Path

import pip
import pytest

CROSS_PLATFORM = os.environ["_XBUILD_PLATFORM"]
CROSS_ARCH = os.environ["_XBUILD_ARCH"]

TOML_PATH = Path(os.environ["_XBUILD_EXPECTED_VALUES_PATH"])
COMMON_TOML_PATH = Path(os.environ["_XBUILD_COMMON_VALUES_PATH"]).parent / "common.toml"

ALL_COMMON_EXPECTED = tomllib.loads(COMMON_TOML_PATH.read_text())
ALL_EXPECTED = tomllib.loads(TOML_PATH.read_text())
EXPECTED = ALL_COMMON_EXPECTED[CROSS_PLATFORM][CROSS_ARCH]
EXPECTED.update(ALL_EXPECTED.get(CROSS_PLATFORM, {}).get(CROSS_ARCH, {}))


def test_sys_platform():
    """`sys.platform` returns the cross platform."""
    assert sys.platform == EXPECTED["sys_platform"]


def test_sys_cross_compiling():
    """The environment identifies as cross-compiling."""
    assert sys.cross_compiling is True


def test_sys_host_platform():
    """The real host platform is recorded before sys.platform is patched."""
    assert sys._host_platform in {"darwin", "linux", "win32"}


def test_sys_multiarch():
    """The multiarch string is as expected."""
    assert sys.implementation._multiarch == EXPECTED["multiarch"]


def test_sys_abiflags():
    """The ABI flags match the cross environment."""
    assert sys.abiflags == EXPECTED["abiflags"]


def test_platform_system():
    """`platform.system()` returns the cross environment value."""
    assert platform.system() == EXPECTED["platform_system"]


def test_uname_machine():
    """`uname.machine()` returns the cross environment value."""
    assert platform.uname().machine == EXPECTED["uname_machine"]


def test_sysconfig_get_platform():
    """`sysconfig.get_platform()` returns the cross environment value."""
    assert sysconfig.get_platform() == EXPECTED["sysconfig_platform"]


def test_sysconfig_get_sysconfigdata_name():
    """The sysconfigdata name is the name for the cross environment"""
    expected_name = (
        f"_sysconfigdata_{EXPECTED['abiflags']}_"
        f"{EXPECTED['sys_platform']}_{EXPECTED['multiarch']}"
    )
    assert sysconfig._get_sysconfigdata_name() == expected_name


@pytest.mark.parametrize(
    "name",
    ["stdlib", "include", "platinclude"],
)
def test_sysconfig_get_paths_target_build(name):
    """Some `sysconfig` paths are localized to the cross environment."""
    paths = sysconfig.get_paths()
    assert paths[name].startswith(sys.base_prefix)


@pytest.mark.parametrize(
    "name",
    ["platstdlib", "purelib", "platlib", "scripts", "data"],
)
def test_sysconfig_get_paths_venv_local(name):
    """Some `sysconfig` paths are *not* localized to the cross environment."""
    paths = sysconfig.get_paths()
    assert paths[name].startswith(sys.prefix)


@pytest.mark.parametrize("name", ["AR", "CC", "CXX"])
def test_clean_sysconfig_get_config_vars(name):
    """Path-containing sysconfig config vars have been cleaned."""
    value = sysconfig.get_config_vars().get(name, "")
    assert "/Users" not in value
    assert "/home" not in value
    assert "/usr" not in value


@pytest.mark.skipif(sys.platform != "ios", reason="iOS-specific check")
def test_platform_ios():
    """iOS platform properties are as expected"""
    ios_ver = platform.ios_ver()
    assert ios_ver.release == EXPECTED["ios_release"]
    assert ios_ver.is_simulator == EXPECTED["ios_is_simulator"]
    assert ios_ver.model == EXPECTED["ios_model"]


@pytest.mark.skipif(sys.platform != "android", reason="Android-specific check")
def test_platform_android():
    """Android platform properties are as expected."""
    android_ver = platform.android_ver()
    assert android_ver.release == EXPECTED["android_release"]
    assert android_ver.api_level == EXPECTED["android_api_level"]
    assert android_ver.manufacturer == EXPECTED["android_manufacturer"]
    assert android_ver.model == EXPECTED["android_model"]
    assert android_ver.device == EXPECTED["android_device"]
    assert android_ver.is_emulator == EXPECTED["android_is_emulator"]


@pytest.mark.skipif(sys.platform != "emscripten", reason="Emscripten-specific check")
def test_platform_emscripten():
    """Emscripten platform properties are as expected."""
    assert platform.libc_ver() == ("emscripten", EXPECTED["emscripten_release"])
    assert sysconfig.get_config_var("PYODIDE_ABI_VERSION") == EXPECTED["pyodide_abi"]


@pytest.mark.skipif(sys.platform != "android", reason="Android-specific check")
def test_sys_android():
    """Android sys properties are as expected."""
    assert sys.getandroidapilevel() == EXPECTED["android_api_level"]


@pytest.mark.parametrize(
    "command",
    [
        pytest.param([sys.executable, "-m", "pip"], id="pip-module"),
        pytest.param([sys.executable, "-Im", "pip"], id="isolated-pip-module"),
        pytest.param([Path(sys.executable).parent / "pip"], id="pip"),
        # Used by `pip --python`, and by build isolation
        pytest.param(
            [sys.executable, Path(pip.__file__).parent / "__pip-runner__.py"],
            id="pip-runner",
        ),
    ],
)
def test_pip(command):
    """`pip` can be run, and uses the markers of the cross environment."""
    # This test validates 2 things:
    # 1. That `pip` can run *at all*. The cross-environment setup needs
    #    to apply special handling for Windows and Emscripten; without
    #    that code, pip crashes.
    # 2. That the environment markers match the cross-environment. Android,
    #    iOS and Emscripten all report os.name == "posix", so an install
    #    with an environment marker of "nt" will be a no-op.
    output = subprocess.check_output(
        [*command, "install", "--no-index", "example; os_name == 'nt'"],
        encoding="utf-8",
    )
    assert "Ignoring example: markers" in output


def test_pip_config():
    """`pip` uses the user configuration files of the host."""

    def user_config(**env):
        output = subprocess.check_output(
            [sys.executable, "-m", "pip", "config", "debug"],
            env={**os.environ, **env},
        )
        return output.split(b"user:")[1]

    assert user_config() == user_config(XBUILD_ENV="off")
