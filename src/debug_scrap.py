import os
import requests
from bs4 import BeautifulSoup

def run_diagnostics():
    # Target an active deep scheme ID link that you noticed had repetitive parameters
    target_url = "https://www.tn.gov.in/scheme_details.php?id=MjAz"
    log_file = "debug_parser.log"
    
    print(f"Connecting to target node: {target_url}")
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    
    try:
        response = requests.get(target_url, headers=headers, timeout=15)
        if response.status_code != 200:
            print(f"❌ Server returned bad status code: {response.status_code}")
            return
            
        soup = BeautifulSoup(response.text, 'html.parser')
        
        with open(log_file, "w", encoding="utf-8") as log:
            log.write("==================================================\n")
            log.write(f"DIAGNOSTIC LOG FOR URL: {target_url}\n")
            log.write("==================================================\n\n")
            
            # TEST 1: Capture Raw HTML snippet of the inner body content pane
            log.write("--- [TEST 1: RAW TARGET CONTAINER HTML] ---\n")
            content_div = soup.find(id="content") or soup.find(class_="innerpage-content")
            if content_div:
                log.write(str(content_div)[:3000]) # Log the first 3000 chars of structural markup
            else:
                log.write("Target information layout wrapper tags NOT detected.\n")
            log.write("\n\n")
            
            # TEST 2: Capture Standard soup.stripped_strings flow 
            log.write("--- [TEST 2: STRIPPED STRINGS OUTPUT FLOW] ---\n")
            for text_fragment in soup.stripped_strings:
                log.write(f"Fragment Line: '{text_fragment}'\n")
            log.write("\n\n")
            
            # TEST 3: Trace DOM element parents to inspect containment repetition loops
            log.write("--- [TEST 3: NESTED DOM NODE INVENTORY] ---\n")
            for index, element in enumerate(soup.find_all(['table', 'tr', 'div', 'p', 'li'])):
                if element.name and len(element.get_text(strip=True)) > 5:
                    log.write(f"Node [{index}] <{element.name}> class={element.get('class')} id={element.get('id')} -> Text Sample: {element.get_text(strip=True)[:80]}...\n")
                    
        print(f"✅ Diagnostics completed successfully! Review the compiled data mapping inside: '{log_file}'")
        
    except Exception as e:
        print(f"❌ Critical exception hit during stream request processing: {e}")

if __name__ == "__main__":
    run_diagnostics()