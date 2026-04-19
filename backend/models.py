from sqlalchemy import Column, Integer, String, Float, Boolean
from geoalchemy2 import Geometry
from database import Base

class ParkingSpot(Base):
    __tablename__ = "parking_spots"
    
    id = Column(Integer, primary_key=True, index=True)
    operator = Column(String, index=True) # e.g., 'EasyPark', 'Indigo', 'City'
    lot_name = Column(String)
    address = Column(String)
    
    # Pricing info
    hourly_rate = Column(Float, nullable=True)
    daily_maximum = Column(Float, nullable=True)
    
    # Real-time data
    total_capacity = Column(Integer, nullable=True)
    current_occupancy = Column(Integer, nullable=True)
    is_realtime = Column(Boolean, default=False)
    
    # Geospatial data mapping to WGS84
    # SpatiaLite will natively support this through GeoAlchemy2
    geom = Column(Geometry(geometry_type='POINT', srid=4326))

class StreetParking(Base):
    __tablename__ = "street_parking_lanes"
    
    id = Column(Integer, primary_key=True, index=True)
    condition = Column(String, index=True) # "free", "ticket", "disc"
    maxstay = Column(String)               # "2 hours"
    time_domain = Column(String)           # "Mo-Fr 09:00-18:00"
    street_name = Column(String)           # "Robson St"
    
    # Store explicitly as a geospatial path
    geom = Column(Geometry(geometry_type='LINESTRING', srid=4326))
