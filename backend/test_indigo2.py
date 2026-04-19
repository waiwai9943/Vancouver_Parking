import requests
from bs4 import BeautifulSoup
import re

def test_indigo_page():
    # Pick a known Indigo Neo lot URL in Vancouver
    url = "https://www.indigoneo.ca/en/car-park/bc004-900-burrard-st"
    print(f"Fetching {url}")
    
    response = requests.get(url)
    html = response.text
    soup = BeautifulSoup(html, 'html.parser')
    
    # 1. Location
    coord_match = re.search(r'(49\.\d+)[^\d-]+(-123\.\d+)', html)
    if coord_match:
        print("Coords:", coord_match.group(1), coord_match.group(2))
    
    # 2. Extract Text to hunt for prices
    body_text = soup.get_text(separator=' ', strip=True).lower()
    
    print("Extracting pricing snippets...")
    # Hunt for $ patterns combined with time
    price_matches = re.finditer(r'\$\d+\.\d{2}', body_text)
    
    # Just print the first 1000 characters of the text so I can reverse engineer the rate structure
    print("\n--- BODY TEXT ---")
    print(body_text[:2000])

if __name__ == "__main__":
    test_indigo_page()
