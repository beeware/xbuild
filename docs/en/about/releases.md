# Release History

<!-- towncrier release notes start -->

## 0.5.1 (2026-12-10)

### Features

* Cross-platform environments created by `xbuild`, `xvenv` or `xpython` can now set a minimum OS version for the environment. Use `ANDROID_API_LEVEL` for Android, and `IPHONEOS_DEPLOYMENT_TARGET` for iOS. ([#116](https://github.com/beeware/xbuild/issues/116))
* `xpython` now has the option to include pre-release and development versions of packages when creating a test environment. ([#117](https://github.com/beeware/xbuild/issues/117))
* Android environments can now be created for 32-bit ARM (`armv7l`) on Python 3.11. ([#120](https://github.com/beeware/xbuild/issues/120))
* iOS support package versions for Python 3.11-3.14 were updated. ([#123](https://github.com/beeware/xbuild/issues/123))

### Bugfixes

* Using `xbuild` on Python versions before 3.11.4 no longer raises an error about the `filter` argument when unpacking `tar` files. ([#118](https://github.com/beeware/xbuild/issues/118))
* It is now possible to run `pip` in an Android cross-platform environment on Windows. In all cross-platform environments, `pip` now uses the configuration of the host machine. ([#119](https://github.com/beeware/xbuild/issues/119))
* Android builds are now downloaded from Google's mirror of Maven Central, which avoids the rate limits Maven Central applies to CI services such as GitHub Actions. ([#122](https://github.com/beeware/xbuild/issues/122))

### Misc

* [#121](https://github.com/beeware/xbuild/issues/121)

## 0.5.0 (2026-11-03)

### Features

* `xpython --work-dir` can now reuse a work directory created by a previous `xpython` invocation, skipping testbed setup and dependency installation. ([#103](https://github.com/beeware/xbuild/issues/103))
* Android is now supported on Python 3.11 and 3.12, using the Python builds published by Chaquopy. `xpython` now uses its own copy of CPython's Android testbed, rather than the copy included in the Android Python build. ([#108](https://github.com/beeware/xbuild/issues/108))
* `xbuild` now supports Emscripten (Pyodide) on Python 3.12-3.14. ([#110](https://github.com/beeware/xbuild/issues/110))

### Bugfixes

* `xvenv` can now convert virtual environments that were created with `virtualenv` or `uv`, in addition to those created by the standard library `venv` module. ([#104](https://github.com/beeware/xbuild/issues/104))
* `xvenv` now uses a symbolic link to the host interpreter in a new virtual environment (except on Windows), matching the behavior of `python -m venv`. Previously the interpreter was copied, which broke environment creation with Python builds that locate `libpython` relative to the executable, such as the python-build-standalone builds managed by `uv`. ([#109](https://github.com/beeware/xbuild/issues/109))

### Misc

* [#106](https://github.com/beeware/xbuild/issues/106), [#110](https://github.com/beeware/xbuild/issues/110), [#112](https://github.com/beeware/xbuild/issues/112), [#113](https://github.com/beeware/xbuild/issues/113)

## 0.4.1 (2026-10-07)

### Features

* `xbuild` now automatically configures the build environment (compiler paths and flags) required for the target platform, removing the need to manually source `android-env.sh` or configure `PATH` before running a build. ([#95](https://github.com/beeware/xbuild/issues/95))
* If the `XBUILD_PATH` environment variable is set, its contents are now prepended to the `PATH` used by `xbuild` when building for a target platform. ([#101](https://github.com/beeware/xbuild/issues/101))

### Bugfixes

* When run inside an active cross-platform environment, `xbuild`, `xvenv` and `xpython` no longer require `--platform`, `--build-details` or `--sysconfig`; they default to the configuration of the current environment. ([#94](https://github.com/beeware/xbuild/issues/94))

### Misc

* [#99](https://github.com/beeware/xbuild/issues/99), [#100](https://github.com/beeware/xbuild/issues/100)

## 0.4.0 (2026-09-25)

### Features

* `xvenv` no longer produces output on success, matching the behavior of `venv` ([#87](https://github.com/beeware/xbuild/issues/87))
* Added a new `xpython` command, providing an entry point for running Python module inside an iOS Simulator or Android emulator/device testbed. ([#90](https://github.com/beeware/xbuild/issues/90))
* Added a `--archive` option to `xvenv`, `xbuild`, and `xpython`, allowing an already-extracted Python build to be used instead of downloading one via `--platform`. ([#92](https://github.com/beeware/xbuild/issues/92))

### Bugfixes

* `xvenv` no longer leaves build-machine-specific absolute paths (e.g. to the `CC`/`AR` provided by the Android NDK) in the localized `sysconfigdata` of a cross-platform environment. ([#10](https://github.com/beeware/xbuild/issues/10))

### Misc

* [#88](https://github.com/beeware/xbuild/issues/88), [#91](https://github.com/beeware/xbuild/issues/91)

## 0.3.0 (2026-09-22)

### Features

* `xvenv` and `xbuild` can now be configured using a `build-details.json` file, as an alternative to a `sysconfig_vars` JSON file or `sysconfigdata` Python file. ([#30](https://github.com/beeware/xbuild/issues/30))
* `xvenv` will now create the target virtual environment if it doesn't already exist, equivalent to running `python -m venv <location>` before conversion. Previously, `xvenv` required the target directory to already exist as a valid virtual environment. ([#79](https://github.com/beeware/xbuild/issues/79))
* `xbuild` and `xvenv` can now download and cache a matching Python build for a target platform automatically, using the `--platform {ios,android,emscripten}` option (with optional `--arch` and `--cache`), instead of requiring a pre-existing Python install and manually-providing the `--sysconfig`/`--build-details` option. ([#81](https://github.com/beeware/xbuild/issues/81))
* Support for cross-building iOS on Python 3.11 and 3.12 was added. ([#82](https://github.com/beeware/xbuild/issues/82))
* Support for Python 3.15 was added. ([#83](https://github.com/beeware/xbuild/issues/83))
* `xbuild` now exposes optional extras (like `virtualenv` and `uv`) that mirror the underlying `build` extras. ([#84](https://github.com/beeware/xbuild/issues/84))
* `xvenv` now supports `--without-pip`, matching `python -m venv`'s own flag, to skip installing pip when `xvenv` creates the target virtual environment. ([#86](https://github.com/beeware/xbuild/issues/86))

### Backward Incompatible Changes

* `xbuild` now requires `build` 1.6.0 or higher. ([#83](https://github.com/beeware/xbuild/issues/83))

### Documentation

* Added full documentation coverage for the `xbuild` and `xvenv` commands, including a command reference, platform-specific tutorials, how-to guides, and a topic guide explaining the cross-compilation mechanism. ([#85](https://github.com/beeware/xbuild/issues/85))

### Misc

* [#82](https://github.com/beeware/xbuild/issues/82), [#84](https://github.com/beeware/xbuild/issues/84)

## 0.2.0 (2025-09-10)

* Added `xbuild`, a PEP 517 build frontend that triggers cross-platform builds using a cross-platform virtual environment created by `xvenv`. Build requirements are installed for the build platform by default, unless listed in a new `target-requires` key in `build-system`, in which case they're installed for the target platform.

## 0.0.1 (2025-09-05)

Initial release.

* Includes `xvenv`, a tool for creating cross platform environments. This has undergone initial testing to verify it works for iOS, Android and Emscripten environments. The created environment is sufficient to trick `pip` into installing binaries for the target platform into the environment; and for tools like `wheel` to trigger builds with compiler invocations derived from `sysconfgdata`. This won't generally result in a *successful* build, as there will usually be other environmental requirements; but the a cross-platform build will be attempted.
