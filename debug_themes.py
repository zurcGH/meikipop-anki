
import sys
import os

# Add src to python path assuming we are in root
sys.path.append(os.getcwd())

from src.config.config import config
from src.gui.settings_dialog import THEMES
from PyQt6.QtGui import QColor

print("--- Initial Config State ---")
print(f"Theme Name: {config.theme_name}")
print(f"BG Color: {config.color_background}")
print(f"FG Color: {config.color_foreground}")

print("\n--- THEMES Dict Dump ---")
for name, data in THEMES.items():
    if name in ["Nazeka", "Academic"]:
        print(f"Theme: {name}")
        print(f"  BG: {data.get('color_background')}")
        print(f"  FG: {data.get('color_foreground')}")

print("\n--- Simulation ---")
# Simulate _apply_theme for Nazeka
theme_name = "Nazeka"
print(f"Applying theme: {theme_name}")
if theme_name in THEMES and theme_name != "Custom":
    theme_data = THEMES[theme_name]
    for key, value in theme_data.items():
        setattr(config, key, value)

print(f"Config after apply Nazeka:")
print(f"BG Color: {config.color_background}")
print(f"FG Color: {config.color_foreground}")

# Simulate _apply_theme for Academic
theme_name = "Academic"
print(f"\nApplying theme: {theme_name}")
if theme_name in THEMES and theme_name != "Custom":
    theme_data = THEMES[theme_name]
    for key, value in theme_data.items():
        setattr(config, key, value)

print(f"Config after apply Academic:")
print(f"BG Color: {config.color_background}")
print(f"FG Color: {config.color_foreground}")
