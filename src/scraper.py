import os
import json
import requests
from bs4 import BeautifulSoup
import time
from urllib.parse import urljoin
import io
import pdfplumber

class TNGovRobustLeafCrawler:
    def __init__(self):
        self.base_url = "https://www.tn.gov.in"
        self.session = requests.Session()
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
        }
        self.session.headers.update(self.headers)
        self.visited_urls = set()
        self.scraped_data = []

    def fetch_soup(self, url):
        if url in self.visited_urls: 
            return None
        try:
            self.visited_urls.add(url)
            res = self.session.get(url, timeout=15)
            if res.status_code == 200:
                return BeautifulSoup(res.text, 'html.parser')
        except: 
            pass
        return None

    def extract_pdf_content(self, url):
        try:
            res = self.session.get(url, timeout=20)
            if res.status_code == 200:
                with pdfplumber.open(io.BytesIO(res.content)) as pdf:
                    pdf_text = ""
                    for page in pdf.pages:
                        text = page.extract_text()
                        if text:
                            pdf_text += text + "\n"
                    return " ".join(pdf_text.split())
        except: 
            pass
        return ""

    def extract_clean_scheme_details(self, soup):
        """Extracts unique key-value pairs directly out of data tables, drops all layout noise."""
        # Clean up script blocks right away
        for tag in soup(["script", "style", "noscript", "header", "footer", "nav"]): 
            tag.extract()

        table_rows = []
        
        # Target the main details grid directly
        detail_table = soup.find('table')
        if detail_table:
            for tr in detail_table.find_all('tr'):
                cells = [td.get_text(" ", strip=True) for td in tr.find_all(['td', 'th']) if td.get_text(strip=True)]
                if len(cells) >= 2:
                    # Clean the cell text and map it as a crisp key-value string
                    key = cells[0].replace(":", "").strip()
                    value = " ".join(cells[1].split())
                    
                    # Ignore empty layout rows
                    if key.lower() in ["back", "print", "close"]: 
                        continue
                    table_rows.append(f"{key}: {value}")
            
            if table_rows:
                return " | ".join(table_rows)

        # Fallback processing if the table isn't present
        fallback_phrases = []
        seen = set()
        
        # Fall back to checking the clear-fix data containers directly
        main_div = soup.find(class_="clear-fix") or soup.find(id="content") or soup.body
        if main_div:
            for text in main_div.stripped_strings:
                clean = text.strip()
                if len(clean) > 5 and clean.lower() not in seen:
                    # Filter out the global layout navigation terms
                    if any(kw in clean.lower() for kw in ["screen reader", "text size", "skip to", "last updated"]):
                        continue
                    seen.add(clean.lower())
                    fallback_phrases.append(clean)
                    
        return " ".join(fallback_phrases)

    def start_crawl(self):
        print("Starting parent index discovery loop...")
        hubs = [
            "https://www.tn.gov.in/schemes.php",
            "https://www.tn.gov.in/formdept_list.php"
        ]
        
        parent_links = []
        for hub in hubs:
            soup = self.fetch_soup(hub)
            if not soup: 
                continue
            for a in soup.find_all('a', href=True):
                full_url = urljoin(self.base_url, a['href'].strip())
                if "dep_id=" in full_url.lower() and full_url not in parent_links:
                    parent_links.append(full_url)

        print(f"Discovered {len(parent_links)} department folders. Processing child sub-links...")
        
        leaf_links = []
        for p_url in parent_links:
            soup = self.fetch_soup(p_url)
            if not soup: 
                continue
            for a in soup.find_all('a', href=True):
                href = a['href'].strip()
                child_url = urljoin(self.base_url, href)
                if "id=" in href or "details.php" in href or child_url.lower().endswith('.pdf'):
                    if child_url not in leaf_links:
                        leaf_links.append(child_url)

        print(f"Unified target index compiled with {len(leaf_links)} deep pages. Starting clean data extraction...")
        
        for index, url in enumerate(leaf_links):
            time.sleep(0.05)
            
            if url.lower().endswith('.pdf'):
                pdf_content = self.extract_pdf_content(url)
                if len(pdf_content) > 10:
                    print(f"[{index + 1}/{len(leaf_links)}] Deep Parsed PDF Asset Form")
                    self.scraped_data.append({
                        "department": url.split('/')[-1],
                        "url": url,
                        "content": f"[Application Form Document Content] {pdf_content}"
                    })
                continue

            child_soup = self.fetch_soup(url)
            if not child_soup: 
                continue
                
            # Extract department context title
            dept_title = "Welfare Department"
            title_node = child_soup.find(id="content1") or child_soup.find(class_="innerpage-heading") or child_soup.find('h1')
            if title_node:
                dept_title = " ".join(title_node.get_text(strip=True).split())

            # Run key-value extraction to drop duplicates completely
            clean_text = self.extract_clean_scheme_details(child_soup)
            
            if len(clean_text) > 15:
                print(f"[{index + 1}/{len(leaf_links)}] Extracted clean profile -> {url}")
                
                structured_payload = (
                    f"MANAGING DEPARTMENT: {dept_title}\n"
                    f"RESOURCE LINK: {url}\n"
                    f"VERIFIED SYSTEM DATA: {clean_text}"
                )
                
                self.scraped_data.append({
                    "department": dept_title,
                    "url": url,
                    "content": structured_payload
                })

    def save(self, path="../data/scraped_services.json"):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(self.scraped_data, f, ensure_ascii=False, indent=4)
        print(f"\nExhaustive scrape finalized! Saved cleanly to: {path}")

if __name__ == "__main__":
    crawler = TNGovRobustLeafCrawler()
    crawler.start_crawl()
    crawler.save()