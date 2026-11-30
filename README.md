# Rhythm IPS Overlay v1.0

A small always-on-top Windows overlay that displays live keys per second (KPS), a rolling input counter, averages, peak KPS, and a 30-second graph. It includes Korean and English UI, configurable key filtering, color transitions, and optional effects.

## Download and run

1. Download `rhythm_ips_overlay.pyw` from this repository or the GitHub release ZIP.
2. Install Python 3 for Windows with Tcl/Tk support.
3. Double-click `rhythm_ips_overlay.pyw`.
4. If double-click does not launch it, open a terminal in this folder and run `py -3 rhythm_ips_overlay.pyw`.

The app records key counts using a Windows global keyboard hook. If a game runs as administrator, run the overlay as administrator too. Exclusive fullscreen games may cover the overlay; windowed or borderless mode is recommended.

## Optional font

The app uses KoPubWorld Dotum Bold when `KoPubWorld Dotum Bold.ttf` is beside the script. Without it, Windows Segoe UI is used. The font file is not included in the public source ZIP. Download it from the [KoPub World font page](https://www.kopus.org/biz-electronic-font2/) and follow the publisher's current terms before redistributing or bundling it.

## Features

- Always-on-top overlay with a resizable window
- Current KPS, rolling total input count, session and since-reset averages, and maximum KPS
- Smooth 30-second KPS graph
- Per-key selection and key capture; Delete removes selected keys
- Korean and English language selection
- KPS color transitions, blue border glow, upward blue particles, and number shine; effects can be toggled individually
- Settings, key choices, window size, and statistics saved locally to `rhythm_ips_data.json`

## Data and privacy

`rhythm_ips_data.json` is created next to the app and stays on the user's computer. It contains local preferences and input statistics. Do not commit this file to a public repository.

## License

The application source code is distributed under the MIT License in `LICENSE`. This license does not cover the optional KoPubWorld font.

## Build information

This v1.0 package is the Python source release and does not include a standalone `.exe`. It uses the Windows Python installation and Tkinter; no third-party Python packages are required.
