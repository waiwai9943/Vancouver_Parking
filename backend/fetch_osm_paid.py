import requests
from sqlalchemy.orm import Session
import sys
import os

# Ensure we can import from database
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from database import SessionLocal
from models import ParkingSpot

def fetch_all_osm_parking():
    print("Querying Overpass API for all remaining Paid Parking in Metro Vancouver...")
    overpass_url = "http://overpass-api.de/api/interpreter"
    
    # Query for all parking in Vancouver that is explicitly tagged as having a fee
    overpass_query = """
    [out:json][timeout:90];
    area["name"="Metro Vancouver Regional District"]->.searchArea;
    (
      node["amenity"="parking"](area.searchArea);
      way["amenity"="parking"](area.searchArea);
    );
    out center;
    """
    
    response = requests.get(overpass_url, params={'data': overpass_query})
    data = response.json()
    elements = data.get('elements', [])
    
    print(f"Found {len(elements)} raw parking polygons/nodes. Filtering for unmapped spots...")
    
    db: Session = SessionLocal()
    
    # Clean up previous OSM miscellaneous paid spots to avoid duplicates
    db.query(ParkingSpot).filter(ParkingSpot.operator == "Various (OSM)").delete()
    db.commit()
    
    inserted = 0
    for el in elements:
        tags = el.get('tags', {})
        
        # We already have free parking (fee=no), so skip those.
        if tags.get('fee') == 'no':
            continue
            
        operator = tags.get('operator', 'Various (OSM)')
        # If it's Impark or EasyPark, we already have them from our official scrapers, so skip to avoid duplicates.
        if "impark" in operator.lower() or "easypark" in operator.lower() or "city of vancouver" in operator.lower():
            continue
            
        name = tags.get('name', 'Public Parking Lot')
        
        # Get coordinates
        lat = el.get('lat') or (el.get('center', {}).get('lat'))
        lon = el.get('lon') or (el.get('center', {}).get('lon'))
        
        if not lat or not lon:
            continue
            
        spot = ParkingSpot(
            operator=operator if operator != "Various (OSM)" else "Independent Lot",
            lot_name=name,
            address="Metro Vancouver",
            is_realtime=False,
            # We don't have absolute hourly rates for these generic OSM spots, so we leave it None
            hourly_rate=None, 
            geom=f"SRID=4326;POINT({lon} {lat})"
        )
        db.add(spot)
        inserted += 1
        
        # Commit in batches of 1000
        if inserted % 1000 == 0:
            db.commit()
            
    db.commit()
    db.close()
    return inserted

if __name__ == "__main__":
    total = fetch_all_osm_parking()
    print(f"Successfully digested {total} independent parking lots from OpenStreetMap into SpatiaLite.")
