from fastapi import FastAPI, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import text, func
from database import get_db, engine, Base
from fastapi.middleware.cors import CORSMiddleware
from models import ParkingSpot, StreetParking
import json

app = FastAPI(title="Greater Vancouver Parking API")

# Allow CORS since Next.js frontend will run on a different port (e.g., 3000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"status": "ok", "message": "Parking API is running"}

@app.get("/api/parking/spots")
def get_parking_spots(limit: int = 4500, db: Session = Depends(get_db)):
    try:
        query = text("""
            SELECT 
                id, operator, lot_name, address, hourly_rate, 
                ST_X(geom) as lon, ST_Y(geom) as lat
            FROM parking_spots
            LIMIT :limit
        """)
        result = db.execute(query, {"limit": limit}).mappings().fetchall()
        
        spots = []
        for row in result:
            spots.append({
                "id": row['id'],
                "operator": row['operator'],
                "lot_name": row['lot_name'],
                "address": row['address'],
                "hourly_rate": row['hourly_rate'],
                "lat": row['lat'],
                "lon": row['lon']
            })
        return spots
    except Exception as e:
        import traceback
        return {"status": "error", "message": str(e), "trace": traceback.format_exc()}

@app.get("/api/parking/search")
def search_parking_spots(lat: float, lon: float, radius: int = 1000, db: Session = Depends(get_db)):
    """Finds spots within 'radius' meters of lat,lon using SpatiaLite ST_Distance"""
    try:
        # Approximate meters to degrees conversion (1 deg ~ 111,000 meters)
        deg_radius = radius / 111000.0
        query = text("""
            SELECT 
                id, operator, lot_name, address, hourly_rate, daily_maximum,
                ST_X(geom) as lon, ST_Y(geom) as lat,
                ST_Distance(geom, MakePoint(:lon, :lat)) * 111000 as distance
            FROM parking_spots
            WHERE ST_Distance(geom, MakePoint(:lon, :lat)) <= :deg_radius
            ORDER BY distance ASC
            LIMIT 100
        """)
        
        result = db.execute(query, {"lon": lon, "lat": lat, "deg_radius": deg_radius}).mappings().fetchall()
        
        spots = []
        for row in result:
            spots.append({
                "id": row['id'],
                "operator": row['operator'],
                "lot_name": row['lot_name'],
                "address": row['address'],
                "hourly_rate": row['hourly_rate'],
                "daily_maximum": row['daily_maximum'],
                "lat": row['lat'],
                "lon": row['lon'],
                "distance_meters": int(row['distance']) if row['distance'] else 0
            })
        return spots
    except Exception as e:
        import traceback
        return {"status": "error", "message": str(e), "trace": traceback.format_exc()}

if __name__ == "__main__":
    import uvicorn
    # uvicorn must be run with the correct path
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
