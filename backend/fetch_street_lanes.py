import requests
from sqlalchemy.orm import Session
import sys
import os

# Ensure we can import from database
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from database import SessionLocal, engine
from models import Base, StreetParking

# Ensure the new table is created
Base.metadata.create_all(bind=engine)

def fetch_street_lanes():
    print("Querying Overpass API for Street Parking Lanes in Vancouver...")
    overpass_url = "http://overpass-api.de/api/interpreter"
    
    # Query ways with explicit parking condition tags. 'out geom' returns latitude/longitude geometry for lines.
    overpass_query = """
    [out:json][timeout:90];
    area["name"="Vancouver"]->.searchArea;
    (
      way["parking:lane:both"](area.searchArea);
      way["parking:lane:left"](area.searchArea);
      way["parking:lane:right"](area.searchArea);
    );
    out geom;
    """
    
    response = requests.get(overpass_url, params={'data': overpass_query})
    data = response.json()
    elements = data.get('elements', [])
    
    print(f"Found {len(elements)} street parking line segments. Processing geometries...")
    
    db: Session = SessionLocal()
    db.query(StreetParking).delete()
    db.commit()
    
    inserted = 0
    for el in elements:
        tags = el.get('tags', {})
        
        # We want to extract 'free' parking lanes with conditions
        condition = tags.get('parking:condition:both') or tags.get('parking:condition:right') or tags.get('parking:condition:left') or "unknown"
        maxstay = tags.get('parking:condition:both:maxstay') or tags.get('parking:condition:right:maxstay') or tags.get('parking:condition:left:maxstay') or tags.get('maxstay') or "No Limit Listed"
        time_domain = tags.get('parking:condition:both:time_domain') or tags.get('parking:condition:right:time_domain') or tags.get('parking:condition:left:time_domain') or "24/7"
        name = tags.get('name', 'Unknown Street')
        
        geometry = el.get('geometry', [])
        if len(geometry) < 2:
            continue
            
        # Construct the WKT LINESTRING (lon lat, lon lat, ...)
        coords = ", ".join([f"{pt['lon']} {pt['lat']}" for pt in geometry])
        linestring = f"SRID=4326;LINESTRING({coords})"
        
        lane = StreetParking(
            condition=condition,
            maxstay=maxstay,
            time_domain=time_domain,
            street_name=name,
            geom=linestring
        )
        db.add(lane)
        inserted += 1
        
    db.commit()
    db.close()
    return inserted

if __name__ == "__main__":
    t = fetch_street_lanes()
    print(f"Successfully processed {t} continuous street parking LineStrings.")
