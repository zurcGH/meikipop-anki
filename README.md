# AI SLOP FORK OF MEIKIPOP WITH ANKI/YOMITAN INTEGRATION

This is an ai slop vibecoded fork of meikipop with anki integration and other yomitan-like features.

## Demo

https://github.com/user-attachments/assets/c1f60509-afc6-4c06-95f9-7498d35a3127
## About this fork

This is a friendly fork of the original project at https://github.com/rtr46/meikipop. Our fork focuses on Anki-first quality-of-life tweaks.

## What I changed

- Added anki card creation, it works like yomitan (mostly)
- Uses yomitan-api to get your dictionaries, no need to import them
- Added support for frequency dictionaries
- Added support for pitch accent dictionaries
- Most features are toggleable, you can have a normal meikipop popup with just anki card creation

## Installation

1. Install Python 3.10+.
2. Clone this fork: `git clone https://github.com/zurcGH/meikipop-anki.git`.
3. Install dependencies: Run `meikipop.install.bat` or `pip install -r requirements.txt`.
4. Setup Yomitan API: Run `install_yomitan_api.bat` or `python scripts/setup_yomitan_api.py`. If you use Firefox or built Yomitan from source, you need to find your extension ID, you can find how to get it here (https://github.com/yomidevs/yomitan-api).
5. Run: `meikipop.run.bat` or `python -m src.main`.
6. Optional: `meikipop.build.bat` to build an exe file, after that you can delete everything except yomitan-api (stored in src).

## How to use

1. Run the app.
2. Right-click the tray icon to change the settings.

## License

Meikipop is licensed under the GNU General Public License v3.0. See `LICENSE` for the full text.

Original credit: https://github.com/rtr46/meikipop
