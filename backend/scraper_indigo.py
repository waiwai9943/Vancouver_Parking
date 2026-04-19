from playwright.sync_api import sync_playwright
import re
import random
from sqlalchemy.orm import Session
from database import SessionLocal
from models import ParkingSpot

def scrape_indigo(limit=5):
    db: Session = SessionLocal()
    db.query(ParkingSpot).filter(ParkingSpot.operator == "Indigo Neo").delete()
    db.commit()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        print("Navigating to IndigoNeo setup...")
        page.goto("https://www.indigoneo.ca/en/map", timeout=60000)
        urls_to_scrape = []
        cities = [
            "Vancouver, BC, Canada", 
            "Burnaby, BC, Canada", 
            "Richmond, BC, Canada", 
            "Surrey, BC, Canada", 
            "New Westminster, BC, Canada", 
            "Coquitlam, BC, Canada", 
            "North Vancouver, BC, Canada",
            "Langley, BC, Canada",
            "Port Coquitlam, BC, Canada"
        ]
        
        for city in cities:
            print(f"Searching {city}...")
            page.fill("#react-select-2-input", city)
            page.wait_for_timeout(1500)
            page.keyboard.press("ArrowDown")
            page.keyboard.press("Enter")
            page.wait_for_timeout(5000)
            
            print("Extracting elements for", city)
            # Since class names with random hashes change, look for the 'brand-button' class
            lot_elements = page.query_selector_all("a.brand-button--link")
            
            for el in lot_elements:
                href = el.get_attribute("href")
                if href and "car-park" in href:
                    if href.startswith("http"):
                        full_url = href
                    else:
                        full_url = "https://www.indigoneo.ca/" + href.lstrip("/")
                    urls_to_scrape.append(full_url)
        
        urls_to_scrape = list(dict.fromkeys(urls_to_scrape))
        print(f"Total unique URLs to scrape across Metro Vancouver: {len(urls_to_scrape)}")
        
        # Shuffle to ensure we get a random distribution across all cities even with a limit
        random.shuffle(urls_to_scrape)
        
        total_inserted = 0
        for url in urls_to_scrape[:limit]:
            try:
                print(f"Scraping {url}...")
                page.goto(url, timeout=30000)
                page.wait_for_selector("h1", timeout=5000)
                
                heading = page.locator("h1").inner_text()
                
                content = page.content()
                coord_match = re.search(r'(49\.\d+)[^\d-]+(-123\.\d+)', content)
                if coord_match:
                    lat, lon = float(coord_match.group(1)), float(coord_match.group(2))
                else:
                    print(f"No coordinates found for {heading}")
                    continue
                
                # Look for price if available
                hourly_rate = None
                
                spot = ParkingSpot(
                    operator="Indigo Neo",
                    lot_name=heading,
                    address=heading, 
                    hourly_rate=hourly_rate, 
                    is_realtime=True,
                    geom=f"SRID=4326;POINT({lon} {lat})"
                )
                db.add(spot)
                db.commit() # Commit inside loop so it streams directly to the frontend immediately!
                total_inserted += 1
            except Exception as e:
                print(f"Error scraping {url}: {e}")
                
        db.close()
        browser.close()
        return total_inserted

if __name__ == "__main__":
    print("Initiating Comprehensive Metro Vancouver Indigo Sweep...")
    t = scrape_indigo(limit=250)
    print(t, "Indigo spots successfully inserted into SpatiaLite.")
