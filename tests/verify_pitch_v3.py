
import sys
import os

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.utils.pitch_renderer import render_pitch_html

def test_renderer():
    print("--- Testing Pitch Renderer (Single Table v3) ---")
    
    cases = [
        ("たべる", 2, "Nakadaka [2]")
    ]
    
    for reading, pos, name in cases:
        html = render_pitch_html(reading, pos)
        print(f"\nCase: {name} ({reading}, {pos})")
        # print(html) 
        
        # Check for Single Table Structure
        # Should have one table, two rows
        if html.count('<tr') >= 2:
             print("[PASS] Two rows found")
        else:
             print(f"[FAIL] Row count mismatch: {html.count('<tr')}")
        
        # Check for Height 3px
        if 'height: 3px' in html:
             print("[PASS] Line row height set to 3px")
        else:
             print("[FAIL] Line row height mismatch")

        # Check for font-size 1px (crucial for small height)
        if 'font-size: 1px' in html:
             print("[PASS] Font size 1px set for line cells")
        else:
             print("[FAIL] Font size correction missing")

if __name__ == "__main__":
    test_renderer()
