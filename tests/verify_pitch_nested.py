
import sys
import os

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.utils.pitch_renderer import render_pitch_html

def test_renderer():
    print("--- Testing Pitch Renderer (Nested Tables) ---")
    
    cases = [
        ("たべる", 2, "Nakadaka [2]")
    ]
    
    for reading, pos, name in cases:
        html = render_pitch_html(reading, pos)
        print(f"\nCase: {name} ({reading}, {pos})")
        # print(html) # Too verbose for simple checks, enable if needed
        
        # Check for Nested Table Structure
        # Outer td should contain inner table
        if '<table' in html and html.count('<table') > 1:
             print("[PASS] Nested tables detected")
        else:
             print("[FAIL] No nested tables found")
             
        # Check for specific rows
        # Line row (Row 1) should have height style
        if 'height: 5px' in html:
            print("[PASS] Line cell height set (5px)")
        else:
            print("[FAIL] Line cell height missing")
            
        # Check for Drop Line
        # Should be border-right on the top cell
        # border-right: 1px solid ...
        if 'border-right: 1px solid' in html:
             print("[PASS] Drop line border found")
        else:
             print("[FAIL] Drop line border missing")

if __name__ == "__main__":
    test_renderer()
