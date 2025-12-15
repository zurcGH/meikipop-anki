
import requests
import json
# import chardet

# Default Yomitan URL from config
API_URL = "http://127.0.0.1:19633"

def debug_lookup(term):
    print(f"--- Debugging '{term}' ---")
    try:
        url = f"{API_URL}/termEntries"
        print(f"POST {url}")
        
        response = requests.post(
            url, 
            json={"term": term}, 
            timeout=5
        )
        
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            # Determine encoding relative to stdout for safer printing? 
            # Python usually handles this, but let's be safe with json.dumps
            json_str = json.dumps(data, indent=2, ensure_ascii=False)
            
            # Print specifically the fields we care about
            entries = data.get('dictionaryEntries', [])
            print(f"Found {len(entries)} entries.")
            for i, entry in enumerate(entries):
                print(f"\nEntry #{i}:")
                # Headwords
                headwords = entry.get('headwords', [])
                print(f"  Headwords (count: {len(headwords)}):")
                for j, hw in enumerate(headwords):
                    print(f"    HW#{j}: {json.dumps(hw, ensure_ascii=False)}")
                # --- SIMULATE CLIENT LOGIC ---
                
                # 1. Harvest all POS from HWs and Tags
                all_pos = set()
                for h in headwords:
                    for wc in h.get('wordClasses', []):
                        all_pos.add(wc)
                    for t in h.get('tags', []):
                         tag_name = t.get('name', t) if isinstance(t, dict) else t
                         if isinstance(tag_name, str) and tag_name.lower() in ['n', 'noun', 'v1', 'v5', 'adj-i', 'adj-na', 'adv', 'uk', 'vk', 'vs']:
                             all_pos.add(tag_name)
                
                # 2. Deconjugation Logic
                deconjugation_process = []
                for h in headwords:
                    sources = h.get('sources', [])
                    for src in sources:
                        reasons = src.get('reasons') or src.get('rules') or []
                        if isinstance(reasons, list):
                            for r in reasons:
                                if r not in deconjugation_process:
                                     deconjugation_process.append(r)
                
                if not deconjugation_process:
                     for h in headwords:
                        sources = h.get('sources', [])
                        for src in sources:
                             orig = src.get('originalText', '')
                             deinf = src.get('deinflectedText', '')
                             if orig and deinf and orig != deinf:
                                 deconjugation_process.append(f"from {orig}")
                                 break 

                print(f"  [SIMULATION] Final POS Pool: {sorted(list(all_pos))}")
                print(f"  [SIMULATION] Final Deconjugation: {deconjugation_process}")
                
                # Definitions
                definitions = entry.get('definitions', [])
                print(f"  Definitions (count: {len(definitions)}):")
                for j, deff in enumerate(definitions):
                    print(f"    Def#{j} Dictionary: {deff.get('dictionary')}")
                    print(f"      Def Tags: {deff.get('tags')}")
                    print(f"      Def WordClasses: {deff.get('wordClasses')}")
                    # Content is usually a list of strings or structured content objects
                    entries_list = deff.get('entries', [])
                    print(f"      Entries (first 3): {json.dumps(entries_list[:3], ensure_ascii=False)}")
                
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    # Test a conjugated word to find deconjugation info ("reasons")
    debug_lookup("食べました")
    # Test a noun to find POS info
    debug_lookup("猫")
