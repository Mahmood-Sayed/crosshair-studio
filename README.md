# Crosshair Studio

A free, lightweight crosshair overlay for Windows with **separate hip-fire and ADS crosshairs**.

![icon](icon.png)

## Features
- Custom crosshair styles: cross, T-cross, dot, circle, X (with or without center dot)
- Adjust color, length, thickness, gap, outline and opacity
- Different crosshair for hip-fire and ADS, switched with the right mouse button
- ADS mode: **hold** or **click** the right mouse button
- Live preview, nudge position, settings saved automatically
- Does not read game memory or the screen. It only checks whether the right mouse button is pressed.

## Download
Get `CrosshairStudio.exe` from the **Releases** page and double-click it. No install needed.

## How to use
1. Set your game to **Borderless Windowed** (overlays can't draw over exclusive fullscreen).
2. Run Crosshair Studio and design your crosshairs.
3. Press **F10** to quit.

## Run from source
Requires Python 3.9+ on Windows (no extra packages).

    python crosshair_studio.py

## Build the .exe yourself
Double-click `build.bat`. The result is `dist\CrosshairStudio.exe`.

## Disclaimer
This is an independent project and is not affiliated with or endorsed by any game developer or publisher.
Game rules about third-party overlays can change, so use it at your own risk and check the rules of the
game you play.

## Support
It's free and always will be. If it helps you, you can support development:
**[Donate](https://github.com/sponsors/Mahmood-Sayed)**

## License
MIT. See `LICENSE`.
