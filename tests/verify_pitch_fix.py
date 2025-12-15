
import sys
import os

# Mock Config
class MockConfig:
    font_size_definitions = 14
    font_size_header = 18
    color_highlight_word = "blue"
    color_highlight_reading = "green"
    color_foreground = "black"
    show_tags = True
    show_frequency = True
    show_deconjugation = True
    show_pos = True
    compact_mode = False

config = MockConfig()

# Mock Entry
class MockSense(dict):
    pass

class MockEntry:
    def __init__(self, written_form, reading, senses, tags, frequency_tags):
        self.written_form = written_form
        self.reading = reading
        self.senses = senses
        self.tags = tags
        self.frequency_tags = frequency_tags
        self.deconjugation_process = []

# Mock Lookup Logic Simulation
def simulate_lookup_merge():
    # Simulate two entries for same word
    entry1 = {
        'id': 1,
        'senses': [{'glosses': ['meaning 1'], 'source': 'General'}],
        'misc': ['uk'],
        'frequency': ['news1']
    }
    entry2 = {
        'id': 2,
        'senses': [{'glosses': ['[HL]'], 'source': 'Kanjium'}],
        'misc': [],
        'frequency': []
    }
    
    entries = [entry1, entry2]
    merged_entries = {}
    written_form = "word"
    
    for e in entries:
        if written_form in merged_entries:
            existing = merged_entries[written_form]
            existing['senses'].extend(e['senses'])
            # tags merge simulation
            continue
            
        merged_entries[written_form] = {
            'written_form': written_form,
            'senses': list(e['senses'])
        }
        
    final = merged_entries[written_form]
    print(f"Final senses count: {len(final['senses'])}")
    for s in final['senses']:
        print(f" - Source: {s['source']}, Gloss: {s['glosses']}")
        
    if len(final['senses']) == 2:
        print("[PASS] Senses merged")
    else:
        print("[FAIL] Senses not merged")

def run_header_test():
    # Verify keyword detection
    senses = [
        {'glosses': ['[HL]'], 'source': 'アクセント辞典', 'pos': []},
        {'glosses': ['[LH]'], 'source': 'NHK Accent', 'pos': []}
    ]
    entry = MockEntry("test", "test", senses, set(), set())
    
    # Keyword logic copy
    pitch_html_list = []
    keywords = ["pitch", "accent", "kanjium", "otogen", "nhk", "shinmeikai", "アクセント", "大辞林"]
    
    for sense in entry.senses:
        source = sense.get('source', 'General')
        is_pitch_source = any(k in source.lower() for k in keywords)
        if is_pitch_source:
             pitch_html_list.append(f"Match: {source}")
             
    print("\n--- Header Keywords Test ---")
    for p in pitch_html_list:
        print(p)
        
    if len(pitch_html_list) == 2:
        print("[PASS] Japanese keywords detected")
    else:
         print("[FAIL] Japanese keywords not detected")

if __name__ == "__main__":
    simulate_lookup_merge()
    run_header_test()
