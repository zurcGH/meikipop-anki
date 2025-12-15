
import sys
import os
import configparser

sys.path.append(os.getcwd())

from src.config.config import config
from src.gui.settings_dialog import THEMES

print("=== START DEBUG ===")

# 1. State: Academic Saved
print("\n[1] Simulating 'Saved as Academic'...")
config.theme_name = "Academic"
# Apply Academic colors manually (as if loaded from file)
acd = THEMES["Academic"]
for k, v in acd.items():
    setattr(config, k, v)

print(f"Current Theme: {config.theme_name}")
print(f"BG: {config.color_background} (Expected Light #FDFBF7)")
print(f"FG: {config.color_foreground} (Expected Dark #212121)")

# 2. Open Settings Dialog simulation
print("\n[2] Open Settings Dialog...")
# Dialog sets combo to "Academic".
# Triggers _apply_theme("Academic").
def _apply_theme_sim(name):
    print(f"   > _apply_theme({name}) called.")
    if name in THEMES and name != "Custom":
        data = THEMES[name]
        for key, value in data.items():
            setattr(config, key, value)

_apply_theme_sim("Academic")
print(f"BG: {config.color_background}")

# 3. User switches to Nazeka
print("\n[3] User switches to Nazeka...")
_apply_theme_sim("Nazeka")
print(f"Current Config State:")
print(f"BG: {config.color_background} (Expected Dark #2E2E2E)")
print(f"FG: {config.color_foreground} (Expected Light #F0F0F0)")

if config.color_background.upper() == "#2E2E2E":
    print("SUCCESS: Nazeka applied correctly.")
else:
    print("FAILURE: Nazeka NOT applied correctly.")

# 4. Dictionary Corruption Check
print("\n[4] Checking THEMES dictionary integrity...")
nazeka = THEMES["Nazeka"]
print(f"Nazeka Dict BG: {nazeka['color_background']}")
if nazeka['color_background'].upper() == "#2E2E2E":
    print("Integrity OK.")
else:
    print("Integrity FAIL.")
