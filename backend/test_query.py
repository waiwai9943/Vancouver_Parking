from database import SessionLocal
from sqlalchemy import text

db = SessionLocal()
try:
    limit = 5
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
    print("Success! Number of spots:", len(spots))
except Exception as e:
    import traceback
    traceback.print_exc()
