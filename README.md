# Pic Thumbnailgrapper

Download YouTube thumbnails as full-size PNGs from the Windows command line.

## Install

Download and run `Pic-Thumbnailgrapper-Setup.exe` from the [latest release](https://github.com/mosasomo/Pic-thumbnailgrapper/releases/latest), then open a new terminal. The installer adds `pic` to your user PATH and bundles Python. It supports 64-bit Windows.

## Use

```powershell
pic https://youtu.be/-2yAEUp9v6M
pic https://youtu.be/-2yAEUp9v6M, https://youtu.be/V3L14JhF1uI
```

Files are saved as `<video-id>.png` in the current folder. `pic` uses the largest size available from YouTube's thumbnail CDN. Quote URLs containing `&`.

## Build the installer

With 64-bit Python 3.14 and [Inno Setup](https://jrsoftware.org/isinfo.php) 6.7 installed, run the following from the repository root. The installer will appear in `release`.

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
.\.venv\Scripts\python.exe build.py 'C:\Program Files (x86)\Inno Setup 6\ISCC.exe'
```
