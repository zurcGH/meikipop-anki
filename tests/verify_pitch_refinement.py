
import sys
import os

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.utils.pitch_renderer import render_pitch_html

def test_renderer():
    print("--- Testing Pitch Renderer (Short Drop) ---")
    
    cases = [
        ("たべる", 2, "Nakadaka [2]")
    ]
    
    for reading, pos, name in cases:
        html = render_pitch_html(reading, pos)
        print(f"\nCase: {name} ({reading}, {pos})")
        print(html)
        
        # Check for Short Drop Logic
        # We expect a nested span with font-size: 5px (or small)
        if "font-size: 5px" in html and "border-left" in html:
            print("[PASS] Short drop span detected")
        else:
            print("[FAIL] Short drop span missing")
            
        # Check for Gap Logic
        # Expect padding: 0 on td
        if "padding: 0;" in html:
             print("[PASS] Padding set to 0 (No Gap)")
        else:
             print(f"[FAIL] Padding might be causing gaps: {html}")

if __name__ == "__main__":
    test_renderer()
