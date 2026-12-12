# Vocolet

Record your voice and download it. Nothing is uploaded.

**Try it: https://vocolet.vercel.app**

## Run

- **Web:** open `index.html` in Edge, Chrome or Firefox.
- **Desktop (Windows):** double-click `Vocolet.bat`. Needs Python 3 and Microsoft Edge. Close the window to stop it.

## Use

- Record, pause, stop, play, then download as WAV.
- Upload opens an audio file in the same player. It downloads unchanged.
- The gear turns noise removal and auto volume on or off for the next recording.
- `R` starts or stops recording. `Space` plays or pauses.

## Good to know

- Recordings live only in the open window. Download what you want to keep.
- WAV files are large: about 6 MB a minute.
- Very long recordings (around an hour or more) may run out of memory.
- The page is blocked from making any network request. The desktop window is Edge, which may do its own background networking.
- The desktop app keeps its Edge settings (such as microphone permission) in `%LOCALAPPDATA%\Vocolet`.

## Icon

`vocolet.ico` is the desktop window icon. `python make_icon.py` redraws it (needs Pillow).

## Test

`node test.mjs` checks the WAV conversion.

## License

[PolyForm Noncommercial 1.0.0](LICENSE): free to use and change for noncommercial purposes.
