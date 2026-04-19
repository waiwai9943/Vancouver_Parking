from playwright.sync_api import sync_playwright
import requests
import re
from sqlalchemy.orm import Session
from database import SessionLocal
from models import ParkingSpot
from bs4 import BeautifulSoup

def extract_hourly_rate(rate_str):
    if not rate_str: return None
    rate_str = rate_str.lower().strip()
    match_hr = re.search(r'\$?\s*(\d+\.\d{2})\s*(?:per hr|for 1 hour|for 1 hr|/ hr|-1h)', rate_str)
    if match_hr:
        return float(match_hr.group(1))
    match_half = re.search(r'\$?\s*(\d+\.\d{2})\s*(?:per 30 min|for 30 min|per 1/2 hr|-1/2h)', rate_str)
    if match_half:
        return float(match_half.group(1)) * 2
    match_any = re.search(r'\$?\s*(\d+\.\d{2})', rate_str)
    if match_any:
        return float(match_any.group(1))
    return None

def fetch_lot(url):
    try:
        response = requests.get(url, timeout=10)
        if response.status_code != 200:
            return None
            
        html = response.text
        soup = BeautifulSoup(html, 'html.parser')
        
        # Extract title
        h1 = soup.select_one('.loc-detail-heading h1')
        title = h1.text.strip() if h1 else "Unknown"
        parts = title.split("-", 1)
        lot_name = parts[0].strip() if len(parts) > 0 else "Unknown"
        address = parts[1].strip() if len(parts) > 1 else title
        
        # Extract Lat/Lon using RegEx matching Leaflet map calls
        coord_match = re.search(r'(49\.\d+)[^\d-]+(-123\.\d+)', html)
        if not coord_match:
            return None
        lat, lon = float(coord_match.group(1)), float(coord_match.group(2))
        
        # Parse Rates
        hourly_rate = None
        daily_max = None
        rate_div = soup.select_one('.basic-rate')
        if rate_div:
            full_text = rate_div.text
            hourly_rate = extract_hourly_rate(full_text)
            daily_match = re.search(r'Maximum \$?(\d+\.\d+)', full_text, re.IGNORECASE)
            if daily_match:
                daily_max = float(daily_match.group(1))
                
        return {
            "operator": "EasyPark",
            "lot_name": lot_name,
            "address": address,
            "lat": lat,
            "lon": lon,
            "hourly_rate": hourly_rate,
            "daily_maximum": daily_max
        }
    except Exception:
        return None

def scrape_easypark():
    db: Session = SessionLocal()
    db.query(ParkingSpot).filter(ParkingSpot.operator == "EasyPark").delete()
    db.commit()

    urls = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        print("Gathering EasyPark Lot URLs via Playwright...")
        page.goto("https://www.easypark.ca/find-parking", timeout=60000)
        page.wait_for_selector("#btn-addresslist", timeout=30000)
        page.click("#btn-addresslist")
        page.wait_for_selector("#addresslist a.loc-detail", timeout=10000)
        urls = page.eval_on_selector_all("#addresslist a.loc-detail", "elements => elements.map(e => e.href)")
        browser.close()
        
    print(f"Found {len(urls)} lot URLs. Fetching rapidly using requests...")
    
    total_inserted = 0
    from concurrent.futures import ThreadPoolExecutor, as_completed
    
    with ThreadPoolExecutor(max_workers=10) as executor:
        future_to_url = {executor.submit(fetch_lot, url): url for url in urls}
        for future in as_completed(future_to_url):
            res = future.result()
            if res:
                spot = ParkingSpot(
                    operator=res["operator"],
                    lot_name=res["lot_name"],
                    address=res["address"],
                    hourly_rate=res["hourly_rate"],
                    daily_maximum=res["daily_maximum"],
                    is_realtime=True,
                    geom=f"SRID=4326;POINT({res['lon']} {res['lat']})"
                )
                db.add(spot)
                total_inserted += 1

    db.commit()
    db.close()
    return total_inserted

if __name__ == "__main__":
    print("Executing Hybrid EasyPark Scraper...")
    total = scrape_easypark()
    print(f"Successfully scraped and inserted {total} EasyPark spots.")
