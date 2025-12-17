# AI SLOP FORK OF MEIKIPOP WITH ANKI/YOMITAN

This is an ai slop vibecoded fork of meikipop with anki integration and other yomitan-like features.

## Demo

https://github.com/user-attachments/assets/580f079e-a515-41cf-9852-d1865368fece

## New Features

- Added anki card creation, it works like yomitan (mostly)
- Uses yomitan-api to automatically get your dictionaries, works with bilingual and monolingual (the ones I tried at least)
- Added support for frequency dictionaries
- Added support for pitch accent dictionaries
- Most features are toggleable, you can have a normal meikipop popup with just anki card creation

## New Settings

<img width="1248" height="967" alt="meikipop-anki" src="https://github.com/user-attachments/assets/58395065-480d-46b9-affd-6d2506ef72cf" />



## Installation

1. Install Python 3.10+.
2. Clone this fork: `git clone https://github.com/zurcGH/meikipop-anki.git`.
3. Install dependencies: `meikipop.install.bat` or `pip install -r requirements.txt`.
4. Setup Yomitan API: `install_yomitan_api.bat` or `python scripts/setup_yomitan_api.py`. If you use Firefox or built Yomitan from source, you need to find your extension ID, you can find how to get it here (https://github.com/yomidevs/yomitan-api).
5. Run: `meikipop.run.bat` or `python -m src.main`.
6. Optional: `meikipop.build.bat` to build an exe file, after that you can delete everything except yomitan-api (stored in src).

## How to use

1. Run the app.
2. Right-click the tray icon to change the settings.

## Acknowledgements

- This is a fork of rtr46's [meikipop](https://github.com/rtr46/meikipop)
- Used code from pnotisdev's [fork](https://github.com/pnotisdev/meikipop) and Kellenok's [fork](https://github.com/Kellenok/meikipop/tree/feature/yomitan-integration)

## License

Meikipop is licensed under the GNU General Public License v3.0. See `LICENSE` for the full text.

Original credit: https://github.com/rtr46/meikipop
