import requests
import json
import re
from sqlalchemy.orm import Session
from database import SessionLocal
from models import ParkingSpot

def extract_hourly_rate(rate_str):
    if not rate_str: return None
    rate_str = rate_str.lower().strip()
    
    # Looking for exact hourly formats e.g. "$9.50 per hr", "$10.00 for 1 hour", "$7.00 -1h"
    match_hr = re.search(r'\$?\s*(\d+\.\d{2})\s*(?:per hr|for 1 hour|for 1 hr|/ hr|-1h)', rate_str)
    if match_hr:
        return float(match_hr.group(1))
    
    # Looking for half hour formats e.g "$5.00 for 30 mins", "per 1/2 hr"
    match_half = re.search(r'\$?\s*(\d+\.\d{2})\s*(?:per 30 min|for 30 min|per 1/2 hr|-1/2h)', rate_str)
    if match_half:
        return float(match_half.group(1)) * 2
        
    # Fallback to the very first dollar amount seen, guessing it's usually the lowest bracket (e.g. half hour or hour)
    match_any = re.search(r'\$?\s*(\d+\.\d{2})', rate_str)
    if match_any:
        # We can conservatively bet it's an hourly or half-hourly. Let's just return it directly (it's better than nothing)
        return float(match_any.group(1))
        
    return None

def scrape_impark_api():
    db: Session = SessionLocal()
    
    # Clear old Impark spots
    db.query(ParkingSpot).filter(ParkingSpot.operator == "Impark").delete()
    db.commit()

    print("Fetching Impark lots from undocumented API...")
    
    # Bounding box for Greater Vancouver
    lat_min, lng_min = 49.00, -123.35
    lat_max, lng_max = 49.45, -122.60
    lat_center = (lat_min + lat_max) / 2
    lng_center = (lng_min + lng_max) / 2
    
    url = f"https://lots.impark.com/api/lots/IMP/en?latLoc={lat_center}&lngLoc={lng_center}&latMin={lat_min}&lngMin={lng_min}&latMax={lat_max}&lngMax={lng_max}&csr=0&branchName="
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "application/json, text/plain, */*",
        "Referer": "https://lots.impark.com/imp"
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        data = response.json()
    except Exception as e:
        print(f"Failed to fetch Impark data: {e}")
        return

    print(f"Intercepted {len(data)} Impark lots.")
    
    inserted = 0
    for lot in data:
        # Ignore if missing coordinates
        loc = lot.get("location", {})
        lat = loc.get("lat")
        lng = loc.get("lng")
        if not lat or not lng:
            continue
            
        lot_name = lot.get("lotName", "Impark Lot")
        address_dict = lot.get("address", {})
        address = address_dict.get("address1", "Unknown Address")
        
        # Parse Rate
        hourly_rate = None
        if lot.get("hasTransientRates") and lot.get("lowestTransientRate"):
            rate_label = lot["lowestTransientRate"].get("value", "")
            hourly_rate = extract_hourly_rate(rate_label)
            
        spot = ParkingSpot(
            operator="Impark",
            lot_name=lot_name,
            address=address,
            hourly_rate=hourly_rate,
            is_realtime=False,
            geom=f"SRID=4326;POINT({lng} {lat})"
        )
        db.add(spot)
        inserted += 1

    db.commit()
    db.close()
    print(f"Successfully committed {inserted} Impark spots across Greater Vancouver to SpatiaLite!")

if __name__ == "__main__":
    scrape_impark_api()
