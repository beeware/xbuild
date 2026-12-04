# Tutorial: building for Android

This tutorial walks through the two most common `xbuild` tasks - creating a cross-platform virtual environment, and building a wheel - targeting Android.

/// note | Before you start

You'll need Android Studio (or the command-line tools), `ANDROID_HOME`, and a JDK with `JAVA_HOME` set, or `java` on the `PATH`. See [Platform setup: Android](../how-to/platform-setup/android.md) for full details.

///

## Set up

Create a virtual environment for your build platform, and install `xbuild`:

/// tab | macOS/Linux

```console
$ python3 -m venv venv
$ source venv/bin/activate
(venv) $ python -m pip install xbuild
```

///

/// tab | Windows

```doscon
C:\...> python3 -m venv venv
C:\...> venv\Scripts\activate
(venv) C:\...> python -m pip install xbuild
```

///

## Create a cross-platform virtual environment

Use `xvenv` to create a cross-platform virtual environment targeting Android (using the `aarch64` architecture, typical for both physical devices and Apple Silicon-hosted emulators):

```console
(venv) $ xvenv --platform android --arch aarch64 x-venv
```

The first time you run this, `xbuild` downloads and caches a copy of Python built for Android. Deactivate your build-platform virtual environment, and activate the new cross-platform one, to confirm it's pretending to be Android:

/// tab | macOS/Linux

```console
(venv) $ deactivate
$ source x-venv/bin/activate
(x-venv) $ python -c "import sys; print(sys.platform)"
android
(x-venv) $ deactivate
```

///

/// tab | Windows

```doscon
(venv) C:\...> deactivate
C:\...> x-venv\Scripts\activate
(x-venv) C:\...> python -c "import sys; print(sys.platform)"
android
(x-venv) C:\...> deactivate
```

///

### Enforcing a minimum Android version

When a cross-platform environment is created, the minimum OS version supported by that environment defaults to the minimum OS version supported by the version of Python being used.

If you want to enforce a different minimum OS version, you can set the `ANDROID_API_LEVEL` environment variable to your preferred minimum version prior to creating your cross platform environment. This will encode your preferred API level as the platform version reported by the environment. For example, to create an Android 11 (API level 30) environment:

/// tab | macOS/Linux

```console
(venv) $ export ANDROID_API_LEVEL=30
(venv) $ xvenv --platform android --arch aarch64 x-venv
```
Then, when the environment is activated:
```console
$ source x-venv/bin/activate
(x-venv) $ python -c "import platform; print(platform.android_ver())"
AndroidVer(release='11', api_level=30, manufacturer='Google', model='sdk_gphone64', device='emu64', is_emulator=True)
```

///

/// tab | Windows

```doscon
(venv) $ set ANDROID_API_LEVEL=30
(venv) $ xvenv --platform android --arch aarch64 x-venv
```

Then, when the environment is activated:

```doscon
C:\...> x-venv\Scripts\activate
(x-venv) C:\...> python -c "import platform; print(platform.android_ver())"
AndroidVer(release='11', api_level=30, manufacturer='Google', model='sdk_gphone64', device='emu64', is_emulator=True)
```

///

You can also define `ANDROID_API_LEVEL` before running individual commands. The value in the current shell environment will always take priority:

/// tab | macOS/Linux

```console
(venv) $ xvenv --platform android --arch aarch64 x-venv
(venv) $ deactivate
$ source x-venv/bin/activate
(x-venv) $ python -c "import platform; print(platform.android_ver())"
AndroidVer(release='7.0', api_level=24, manufacturer='Google', model='sdk_gphone64', device='emu64', is_emulator=True)
(x-venv) $ ANDROID_API_LEVEL=30 python -c "import platform; print(platform.android_ver())"
AndroidVer(release='11', api_level=30, manufacturer='Google', model='sdk_gphone64', device='emu64', is_emulator=True)
```

///

/// tab | Windows

```doscon
(venv) $ xvenv --platform android --arch aarch64 x-venv
(venv) C:\...> deactivate
C:\...> x-venv\Scripts\activate
(x-venv) C:\...> python -c "import platform; print(platform.android_ver())"
AndroidVer(release='7.0', api_level=24, manufacturer='Google', model='sdk_gphone64', device='emu64', is_emulator=True)
(x-venv) C:\...> set ANDROID_API_LEVEL=30
(x-venv) C:\...> python -c "import platform; print(platform.android_ver())"
AndroidVer(release='11', api_level=30, manufacturer='Google', model='sdk_gphone64', device='emu64', is_emulator=True)
```

///

## Build a wheel

If you have a project that contains a PEP 517 build configuration and has binary modules, you can build a binary wheel for Android using:

/// tab | macOS/Linux

```console
$ source venv/bin/activate
(venv) $ xbuild tests/samples/test1 --platform android --arch aarch64
```

///

/// tab | Windows

At present, it is not possible to build Android binary wheels on Windows. You'll need

///

This produces a wheel in `tests/samples/test1/dist/`. Confirm it's a real compiled binary wheel, not a pure-Python one, by checking its filename - it should look something like `test1-0.1.0-cp313-cp313-android_24_arm64_v8a.whl`, not `test1-0.1.0-py3-none-any.whl`.

## Next steps

- [How to create a cross-platform virtual environment](../how-to/create-cross-venv.md) covers more advanced `xvenv` usage, like bringing your own Python build.
- [How to run a build](../how-to/run-a-build.md) covers more advanced `xbuild` usage, like target-platform build dependencies.
- [How `xbuild` works](../topics/how-it-works.md) explains the mechanism behind the cross-platform environment.
