import requests
import re
import json

def fetch_easypark():
    print("Fetching EasyPark HTML wrapper...")
    html = requests.get("https://www.easypark.ca/find-parking").text
    
    # Let's search for map clusters or JSON objects
    # Often it looks like: var locations = [...] or window.__INITIAL_STATE__ = {...}
    
    # Try to find anything resembling a JSON list of objects containing 'lat' or 'lng' or 'lot'
    matches = re.findall(r'(\[.*?lat.*lng.*?\])', html, re.DOTALL | re.IGNORECASE)
    
    if matches:
        print(f"Found {len(matches)} potential JSON array blocks!")
        for m in matches[:1]:
            print("Snippet:", m[:500])
    else:
        print("No immediate JSON arrays found. Searching for 'locations' variables...")
        loc_matches = re.findall(r'locations\s*=\s*(\[.*?\]);', html, re.DOTALL)
        if loc_matches:
            print("Found 'locations' array!")
            print(loc_matches[0][:500])
        else:
            print("Nothing obvious. Let's dump the first 1000 characters of <script> tags.")
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(html, 'html.parser')
            for script in soup.find_all('script'):
                if script.string and 'lat' in script.string.lower():
                    print("Found script containing 'lat':")
                    print(script.string[:1000])
                    print("---")

if __name__ == "__main__":
    fetch_easypark()
