import requests
from sqlalchemy.orm import Session
from database import SessionLocal
from models import ParkingSpot

def fetch_osm_parking():
    db: Session = SessionLocal()
    
    # Clear only the free OSM spots so we can regenerate them
    db.query(ParkingSpot).filter(ParkingSpot.operator == "Free Parking").delete()
    db.commit()

    print("Fetching free and time-limited parking from OpenStreetMap Overpass API...")
    
    overpass_url = "http://overpass-api.de/api/interpreter"
    overpass_query = """
    [out:json][timeout:25];
    area["name"="Metro Vancouver Regional District"]->.searchArea;
    (
      node["amenity"="parking"]["fee"="no"](area.searchArea);
      way["amenity"="parking"]["fee"="no"](area.searchArea);
      node["amenity"="parking"]["maxstay"](area.searchArea);
      way["amenity"="parking"]["maxstay"](area.searchArea);
      node["parking:condition"="free"](area.searchArea);
      way["parking:condition"="free"](area.searchArea);
    );
    out center;
    """
    
    try:
        response = requests.post(overpass_url, data={'data': overpass_query})
        data = response.json()
    except Exception as e:
        print("Failed to fetch from Overpass API:", e)
        return

    elements = data.get("elements", [])
    print(f"Found {len(elements)} free/limited parking amenities.")
    
    inserted = 0
    for el in elements:
        tags = el.get("tags", {})
        
        maxstay = tags.get("maxstay", "")
        base_name = tags.get("name", tags.get("description", "Public Free Parking"))
        
        # Build a descriptive name
        lot_name = base_name
        if maxstay:
            lot_name = f"{base_name} (Max: {maxstay})"
        elif tags.get("fee") == "no":
            lot_name = f"{base_name} (Free)"
        
        # Get coordinates
        if el["type"] == "node":
            lat, lon = el["lat"], el["lon"]
        else:
            center = el.get("center", {})
            lat, lon = center.get("lat"), center.get("lon")
            
        if not lat or not lon:
            continue
            
        spot = ParkingSpot(
            operator="Free Parking",
            lot_name=lot_name,
            address=tags.get("addr:street", "Various Locations"),
            hourly_rate=0.0, # Explicitly zero to signify FREE
            daily_maximum=0.0,
            is_realtime=False,
            geom=f"SRID=4326;POINT({lon} {lat})"
        )
        db.add(spot)
        inserted += 1

    db.commit()
    db.close()
    print(f"Successfully inserted {inserted} Free/Time-Limited parking spots across Greater Vancouver!")

if __name__ == "__main__":
    fetch_osm_parking()
