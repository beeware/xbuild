"""Live, end-to-end verification of xvenv's cross-platform venv conversion.

Drives the real `xvenv` CLI (no mocking) to create real cross-platform
venvs against real downloaded official Python builds, for both of xvenv's
documented usages, then runs a real nested pytest suite inside each
resulting cross-venv's own interpreter to verify its self-reported
sys/platform/sysconfig metadata against hardcoded ground-truth values.

Requires network access (downloads real Python builds on first run per
platform/arch/Python-version combination; cached afterwards via the
existing XBUILD_CACHE/platformdirs resolution in xvenv.fetch.resolve_cache_path()).
"""

import os
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

from xvenv.platforms.emscripten import PYODIDE_VERSIONS

_HERE = Path(__file__).parent
INNER_PATCHED_DIR = _HERE / "_inner" / "patched"
INNER_DISABLED_DIR = _HERE / "_inner" / "disabled"
EXPECTED_VALUES_DIR = _HERE / "expected_values"

IOS_SKIPS = [
    pytest.mark.skipif(
        sys.platform != "darwin",
        reason="iOS tests can only be run on macOS",
    ),
    pytest.mark.iOS,
]
ANDROID_SKIPS = [
    pytest.mark.android,
]

EMSCRIPTEN_SKIPS = [
    pytest.mark.skipif(
        sys.platform == "win32",
        reason="Emscripten cross venvs are not supported on Windows",
    ),
    pytest.mark.skipif(
        f"{sys.version_info.major}.{sys.version_info.minor}" not in PYODIDE_VERSIONS,
        reason="No Pyodide release for this Python version",
    ),
    pytest.mark.emscripten,
]

IOS_CASES = [
    pytest.param("ios", "arm64-iphonesimulator", id="ios-arm64-sim", marks=IOS_SKIPS),
    pytest.param("ios", "x86_64-iphonesimulator", id="ios-x86_64-sim", marks=IOS_SKIPS),
    pytest.param("ios", "arm64-iphoneos", id="ios-arm64-device", marks=IOS_SKIPS),
]
ANDROID_CASES = [
    pytest.param("android", "aarch64", id="android-aarch64", marks=ANDROID_SKIPS),
    pytest.param("android", "x86_64", id="android-x86_64", marks=ANDROID_SKIPS),
    pytest.param(
        "android",
        "armv7l",
        id="android-armv7l",
        marks=[
            pytest.mark.skipif(
                sys.version_info[:2] != (3, 11),
                reason="32-bit Android is only available on Python 3.11",
            ),
            *ANDROID_SKIPS,
        ],
    ),
]
EMSCRIPTEN_CASES = [
    pytest.param(
        "emscripten", "wasm32", id="emscripten-wasm32", marks=EMSCRIPTEN_SKIPS
    ),
]

CASES = IOS_CASES + ANDROID_CASES + EMSCRIPTEN_CASES


def _expected_values_path() -> Path:
    version = f"{sys.version_info.major}.{sys.version_info.minor}"
    path = EXPECTED_VALUES_DIR / f"{version}.toml"
    if not path.is_file():
        pytest.fail(
            f"No expected-values file for Python {version}; "
            f"add tests/live/expected_values/{version}.toml"
        )
    return path


def _install_pytest(venv_python: Path) -> None:
    subprocess.run(
        [str(venv_python), "-m", "pip", "install", "pytest"],
        env={**os.environ, "XBUILD_ENV": "off"},
        check=True,
        capture_output=True,
        text=True,
    )


def _run_inner_suite(venv_python: Path, inner_dir: Path, extra_env: dict) -> None:
    result = subprocess.run(
        [str(venv_python), "-m", "pytest", str(inner_dir), "-vv"],
        env={**os.environ, **extra_env},
        check=False,
    )
    assert result.returncode == 0, "inner test suite failed"


def venv_python_exe(venv_path: Path) -> Path:
    """Determine the executable name for Python in the venv."""
    if sys.platform == "win32":
        venv_python = venv_path / "Scripts" / "python"
    else:
        venv_python = venv_path / "bin" / "python"
    return venv_python


REPO_ROOT = _HERE.parents[1]


def _install_xbuild(venv_python: Path) -> None:
    """Install this checkout of xbuild into a (cross-)venv, so its xvenv/
    xbuild/xpython commands can be run from inside that environment."""
    result = subprocess.run(
        [str(venv_python), "-m", "pip", "install", str(REPO_ROOT)],
        env={**os.environ, "XBUILD_ENV": "off"},
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, (
        f"Failed to install xbuild into {venv_python}:\n"
        f"--- stdout ---\n{result.stdout}\n--- stderr ---\n{result.stderr}"
    )


def _verify_patched(
    venv_path: Path,
    expected_path: Path,
    platform_name: str,
    arch: str,
    extra_env: dict[str, str] | None = None,
) -> None:
    if extra_env is None:
        extra_env = {}
    venv_python = venv_python_exe(venv_path)
    _install_pytest(venv_python)
    _run_inner_suite(
        venv_python,
        INNER_PATCHED_DIR,
        {
            "_XBUILD_EXPECTED_VALUES_PATH": str(expected_path),
            "_XBUILD_COMMON_VALUES_PATH": str(expected_path),
            "_XBUILD_PLATFORM": platform_name,
            "_XBUILD_ARCH": arch,
            **extra_env,
        },
    )


@pytest.mark.live
def test_convert_existing_venv(tmp_path):
    """xvenv converts an already-existing native venv in place."""
    expected_path = _expected_values_path()

    venv_path = tmp_path / "x-venv"
    subprocess.run([sys.executable, "-m", "venv", str(venv_path)], check=True)
    # Convert to an iOS
    subprocess.run(
        [
            sys.executable,
            "-m",
            "xvenv",
            "--platform",
            "android",
            "--arch",
            "aarch64",
            str(venv_path),
        ],
        check=True,
    )

    _verify_patched(venv_path, expected_path, platform_name="android", arch="aarch64")


@pytest.mark.live
def test_convert_existing_virtualenv(tmp_path):
    """xvenv converts an already-existing venv created by the third-party
    virtualenv package, rather than the stdlib venv module (#104)."""
    expected_path = _expected_values_path()

    venv_path = tmp_path / "x-venv"
    subprocess.run([sys.executable, "-m", "virtualenv", str(venv_path)], check=True)
    # Convert to an Android venv
    subprocess.run(
        [
            sys.executable,
            "-m",
            "xvenv",
            "--platform",
            "android",
            "--arch",
            "aarch64",
            str(venv_path),
        ],
        check=True,
    )

    _verify_patched(venv_path, expected_path, platform_name="android", arch="aarch64")


@pytest.mark.live
def test_convert_existing_uv_venv(tmp_path):
    """xvenv converts an already-existing venv created by uv, rather than the
    stdlib venv module."""
    expected_path = _expected_values_path()

    venv_path = tmp_path / "x-venv"
    subprocess.run(
        [
            sys.executable,
            "-m",
            "uv",
            "venv",
            "--seed",
            "--python",
            sys.executable,
            str(venv_path),
        ],
        check=True,
    )
    # Convert to an Android venv
    subprocess.run(
        [
            sys.executable,
            "-m",
            "xvenv",
            "--platform",
            "android",
            "--arch",
            "aarch64",
            str(venv_path),
        ],
        check=True,
    )

    _verify_patched(venv_path, expected_path, platform_name="android", arch="aarch64")


@pytest.mark.parametrize(("platform_name", "arch"), CASES)
@pytest.mark.live
def test_create_xvenv(tmp_path, platform_name, arch):
    """xvenv can creates a brand new cross-platform venv."""
    expected_path = _expected_values_path()

    venv_path = tmp_path / "x-venv"
    subprocess.run(
        [
            sys.executable,
            "-m",
            "xvenv",
            "--platform",
            platform_name,
            "--arch",
            arch,
            str(venv_path),
        ],
        check=True,
    )

    _verify_patched(venv_path, expected_path, platform_name=platform_name, arch=arch)

    # Install-time min OS version override check: reuses this same cross-venv
    # rather than creating a third one, since behavior doesn't depend on how the
    # venv was originally created.

    overrides_path = tmp_path / "overrides.toml"
    if platform_name == "ios":
        overrides_path.write_text(
            textwrap.dedent("""
                [ios."arm64-iphonesimulator"]
                sysconfig_platform = "ios-24.0-arm64-iphonesimulator"
                ios_release = "24.0"

                [ios."x86_64-iphonesimulator"]
                sysconfig_platform = "ios-24.0-x86_64-iphonesimulator"
                ios_release = "24.0"

                [ios."arm64-iphoneos"]
                sysconfig_platform = "ios-24.0-arm64-iphoneos"
                ios_release = "24.0"
            """)
        )
    elif platform_name == "android":
        overrides_path.write_text(
            textwrap.dedent("""
                [android.aarch64]
                sysconfig_platform = "android-35.7-arm64_v8a"
                android_release = "15"
                android_api_level = 35

                [android.armv7l]
                sysconfig_platform = "android-35.7-armeabi_v7a"
                android_release = "15"
                android_api_level = 35

                [android.x86_64]
                sysconfig_platform = "android-35.7-x86_64"
                android_release = "15"
                android_api_level = 35
            """)
        )
    else:
        overrides_path = expected_path

    _verify_patched(
        venv_path,
        expected_path,
        platform_name=platform_name,
        arch=arch,
        extra_env={
            "_XBUILD_EXPECTED_VALUES_PATH": str(overrides_path),
            "IPHONEOS_DEPLOYMENT_TARGET": "24.0",
            "ANDROID_API_LEVEL": "35.7",
        },
    )

    # Disabled-mode check: reuses this same cross-venv rather than creating
    # a third one, since disabled-mode behavior doesn't depend on how the
    # venv was originally created.
    _run_inner_suite(
        venv_python_exe(venv_path),
        INNER_DISABLED_DIR,
        {"XBUILD_ENV": "off"},
    )


@pytest.mark.live
def test_create_xvenv_from_current_env(tmp_path):
    """Inside a cross-venv, xvenv with no configuration arguments creates a
    new cross-venv matching the current one (#94)."""
    expected_path = _expected_values_path()

    outer_path = tmp_path / "outer-venv"
    subprocess.run(
        [
            sys.executable,
            "-m",
            "xvenv",
            "--platform",
            "android",
            "--arch",
            "aarch64",
            str(outer_path),
        ],
        check=True,
    )
    outer_python = venv_python_exe(outer_path)
    _install_xbuild(outer_python)

    inner_path = tmp_path / "inner-venv"
    subprocess.run(
        [str(outer_python), "-m", "xvenv", str(inner_path)],
        check=True,
    )

    _verify_patched(inner_path, expected_path, platform_name="android", arch="aarch64")


@pytest.mark.parametrize(("platform_name", "arch"), IOS_CASES + ANDROID_CASES)
@pytest.mark.live
def test_environment_min_os_version(tmp_path, platform_name, arch):
    """The minimum OS deployment target defined where the environment was created
    persists into the created environment."""
    expected_path = _expected_values_path()

    venv_path = tmp_path / "x-venv"
    # Create the venv in an environment with a minimum OS version defined.
    # Use OS versions that definitely don't exist, to make 100% certain
    # we're seeing an override.
    subprocess.run(
        [
            sys.executable,
            "-m",
            "xvenv",
            "--platform",
            platform_name,
            "--arch",
            arch,
            str(venv_path),
        ],
        check=True,
        env={
            **os.environ,
            "IPHONEOS_DEPLOYMENT_TARGET": "24.0",
            "ANDROID_API_LEVEL": "35.7",
        },
    )

    overrides_path = tmp_path / "overrides.toml"
    overrides_path.write_text(
        textwrap.dedent("""
            [android.aarch64]
            sysconfig_platform = "android-35.7-arm64_v8a"
            android_release = "15"
            android_api_level = 35

            [android.armv7l]
            sysconfig_platform = "android-35.7-armeabi_v7a"
            android_release = "15"
            android_api_level = 35

            [android.x86_64]
            sysconfig_platform = "android-35.7-x86_64"
            android_release = "15"
            android_api_level = 35

            [ios."arm64-iphonesimulator"]
            sysconfig_platform = "ios-24.0-arm64-iphonesimulator"
            ios_release = "24.0"

            [ios."x86_64-iphonesimulator"]
            sysconfig_platform = "ios-24.0-x86_64-iphonesimulator"
            ios_release = "24.0"

            [ios."arm64-iphoneos"]
            sysconfig_platform = "ios-24.0-arm64-iphoneos"
            ios_release = "24.0"
        """)
    )
    _verify_patched(
        venv_path,
        expected_path,
        platform_name=platform_name,
        arch=arch,
        extra_env={
            "_XBUILD_EXPECTED_VALUES_PATH": str(overrides_path),
        },
    )
