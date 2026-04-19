import requests
from sqlalchemy.orm import Session
from database import SessionLocal, engine, Base
from models import ParkingSpot
import re

API_URL = "https://opendata.vancouver.ca/api/explore/v2.1/catalog/datasets/parking-meters/records"

def parse_rate(rate_str):
    if not rate_str:
        return None
    # Extract numeric part from string like "$2.00" or "$2.50 / hr"
    match = re.search(r'\$?(\d+\.\d+)', str(rate_str))
    if match:
        return float(match.group(1))
    return None

def fetch_and_store_meters():
    db: Session = SessionLocal()
    
    # First, let's clear existing City meters to avoid duplicates on re-run
    db.query(ParkingSpot).filter(ParkingSpot.operator == "City of Vancouver").delete()
    db.commit()

    print("Fetching parking meters from City of Vancouver Open Data...")
    
    limit = 100
    offset = 0
    total_inserted = 0
    
    while True:
        res = requests.get(f"{API_URL}?limit={limit}&offset={offset}")
        if res.status_code != 200:
            print(f"Error fetching data: {res.status_code}")
            break
            
        data = res.json()
        results = data.get('results', [])
        
        if not results:
            break
            
        for record in results:
            # Extract coordinates
            lon = record.get('geo_point_2d', {}).get('lon')
            lat = record.get('geo_point_2d', {}).get('lat')
            
            if not lon or not lat:
                continue
                
            rate = parse_rate(record.get('rate_9am_6pm'))
            default_rate = parse_rate(record.get('rate_6pm_10pm'))
            # Prefer daytime rate, fallback to evening rating
            final_rate = rate if rate is not None else default_rate
            
            wkt_geom = f"SRID=4326;POINT({lon} {lat})"
            
            spot = ParkingSpot(
                operator="City of Vancouver",
                lot_name=f"Meter {record.get('meter_id', 'Unknown')}",
                address=f"Head: {record.get('meter_head', 'Pay Station')}",
                hourly_rate=final_rate,
                is_realtime=False,
                geom=wkt_geom
            )
            db.add(spot)
            total_inserted += 1
            
        db.commit()
        print(f"Inserted {total_inserted} records...")
        
        offset += limit
        
        # OpenData portal total_count check to break loop early if done
        if offset >= data.get('total_count', 0):
            break

    print(f"Finished! Successfully inserted {total_inserted} parking meters.")
    db.close()

if __name__ == "__main__":
    fetch_and_store_meters()
