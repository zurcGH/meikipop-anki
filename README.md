# AI SLOP FORK OF MEIKIPOP WITH ANKI/YOMITAN

This is an ai slop vibecoded fork of meikipop with anki integration and other yomitan-like features.

## Demo

https://github.com/user-attachments/assets/580f079e-a515-41cf-9852-d1865368fece

## New Features

- Anki card creation, it works like yomitan (mostly)
- Shows frequency and pitch accent
- Uses yomitan-api to automatically get your dictionaries, works with bilingual and monolingual (the ones I tried at least)
- Most features are toggleable, you can have a normal meikipop popup with just anki card creation

## New Settings

<img width="1248" height="967" alt="meikipop-anki" src="https://github.com/user-attachments/assets/58395065-480d-46b9-affd-6d2506ef72cf" />



## Installation

1. Install Python 3.10+.
2. Clone this fork: `git clone https://github.com/zurcGH/meikipop-anki.git`.
3. Install dependencies: `meikipop.install.bat` or `pip install -r requirements.txt`.
4. Install Yomitan API: `install_yomitan_api.bat` or `python scripts/setup_yomitan_api.py`. If you use Firefox or built Yomitan from source, you need to find your extension ID, you can find how to get it [here](https://github.com/yomidevs/yomitan-api).
5. Run: `meikipop.run.bat` or `python -m src.main`.
6. Optional: `meikipop.build.bat` to build an exe file, after that you can delete everything except the yomitan-api folder (stored in src).

<details>
<summary>Linux / Wayland (alpha)</summary>

Wayland support is ported from upstream [meikipop](https://github.com/rtr46/meikipop). On a Wayland session, meikipop runs its windows under XWayland and captures the screen through the xdg-desktop-portal ScreenCast API (PipeWire + GStreamer). The first run shows the portal's screen picker; the choice is remembered in `~/.cache/meikipop-anki/`.

* make sure XWayland works
* install PyGObject in your environment: `pip install pygobject`
* install the OS dependencies for your distribution, for example:
  * Fedora: `sudo dnf install libxcb xcb-util xcb-util-cursor libxkbcommon-x11 libxkbcommon xcb-util-wm xcb-util-keysyms pipewire-gstreamer`
  * Ubuntu: `sudo apt install cmake libcairo2-dev libgirepository-2.0-dev libgstreamer1.0-dev gstreamer1.0-pipewire libxcb-xkb-dev libxcb-cursor-dev libxcb-xinerama0 libxkbcommon-x11-0 libxcb-cursor0 libxcb-icccm4 libxcb-keysyms1-dev libxcb-shape0`
  * Arch: `sudo pacman -S cairo gst-plugin-pipewire gst-plugins-base xcb-util-cursor`
* on KDE Plasma, meikipop loads a small KWin script to read the real cursor position. On other desktops the cursor is only visible to meikipop over XWayland windows, so popups won't appear over native Wayland apps. If that's your case, run the app showing the text under XWayland (e.g. `MOZ_ENABLE_WAYLAND=0` for Firefox, `--ozone-platform=x11` for Chromium-based apps)
</details>

## Acknowledgements

- This is a fork of rtr46's [meikipop](https://github.com/rtr46/meikipop)
- Used code from pnotisdev's [fork](https://github.com/pnotisdev/meikipop) and Kellenok's [fork](https://github.com/Kellenok/meikipop/tree/feature/yomitan-integration)

## License

Meikipop is licensed under the GNU General Public License v3.0. See `LICENSE` for the full text.

Original credit: https://github.com/rtr46/meikipop
