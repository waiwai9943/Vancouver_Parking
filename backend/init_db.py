from database import engine, Base
from sqlalchemy import text
import models

print("Initializing SpatiaLite metadata...")
with engine.connect() as conn:
    print("Executing InitSpatialMetaData(1)...")
    try:
        conn.execute(text("SELECT InitSpatialMetaData(1);"))
        conn.commit()
    except Exception as e:
        print("Metadata might already exist:", e)

print("Creating SpatiaLite tables...")
Base.metadata.create_all(bind=engine)
print("Database initialized successfully!")
