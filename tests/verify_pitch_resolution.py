import sys
import os
import re

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.utils.pitch_renderer import render_pitch_html

def test_resolution():
    print("--- Testing Pitch Renderer Resolution ---")
    
    # Scale factor we expect
    SCALE = 20
    
    reading = "たべる"
    pos = 2
    
    html = render_pitch_html(reading, pos)
    
    # Extract SVG
    # data:image/svg+xml;base64,....
    # We can just check the <img> tag attributes first
    
    # 1. Check img width/height (should be unscaled)
    # 3 morae * 20 = 60
    # height = 25
    if 'width="60"' in html and 'height="25"' in html:
        print("[PASS] <img> tag dimensions are correct (unscaled)")
    else:
        print(f"[FAIL] <img> tag dimensions incorrect: {html}")
        
    # 2. Decode SVG to check internal coords
    import base64
    match = re.search(r'base64,([^"]+)"', html)
    if match:
        b64_svg = match.group(1)
        svg_xml = base64.b64decode(b64_svg).decode('utf-8')
        
        # Check viewBox
        # width = 3 * 20 * 20 = 1200
        # height = 25 * 20 = 500
        expected_viewbox = 'viewBox="0 0 1200 500"'
        if expected_viewbox in svg_xml:
             print(f"[PASS] SVG viewBox is scaled: {expected_viewbox}")
        else:
             print(f"[FAIL] SVG viewBox mismatch. Got: {svg_xml[:100]}...")
             
        # Check a coordinate
        # y_text = 20 * 20 = 400
        if 'y="400"' in svg_xml:
            print("[PASS] SVG internal y coordinate is scaled (400)")
        else:
            print("[FAIL] SVG internal y coordinate check failed")

        # Check font size
        # 14 * 20 = 280
        if 'font-size="280"' in svg_xml:
            print("[PASS] Font size is scaled (280)")
        else:
            print("[FAIL] Font size check failed")
            
    else:
        print("[FAIL] Could not extract base64 SVG")

if __name__ == "__main__":
    test_resolution()
