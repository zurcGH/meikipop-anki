
import sys
import os

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.config.config import config
from src.dictionary.customdict import Dictionary

def debug_dictionary_sources():
    print("--- Debugging Dictionary Sources ---")
    print(f"Extra Dictionaries Dir: {config.extra_dictionaries_dir}")
    
    d = Dictionary()
    
    # Load extra dictionaries
    if config.extra_dictionaries_dir and os.path.exists(config.extra_dictionaries_dir):
        d.import_yomichan_directory(config.extra_dictionaries_dir)
    else:
        print("Extra dictionaries directory not found or not set.")
        return

    # Collect unique sources
    sources = set()
    for entry in d.entries:
        # Check source at entry level if available (yomichan import sets it)
        # But wait, my customdict structure:
        # entry = { ..., 'senses': [{'source': 'Title', ...}], 'source': 'Title' }
        
        # Check 'source' key in entry
        if 'source' in entry:
            sources.add(entry['source'])
            
        # Also check senses just in case
        for sense in entry.get('senses', []):
            if 'source' in sense:
                sources.add(sense['source'])
                
    print("\nFound Dictionary Sources:")
    for s in sources:
        print(f" - '{s}'")
        
if __name__ == "__main__":
    debug_dictionary_sources()
