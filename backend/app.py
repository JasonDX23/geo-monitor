from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import asyncio
import httpx
import csv
import io
import pandas as pd
import zipfile

app = FastAPI()

# 2. Define the allowed origins (your frontend URLs)
origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

# 3. Add the middleware to your application instance
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows absolutely any website/port to connect
    allow_credentials=False,  # Must be False if allow_origins=["*"]
    allow_methods=["*"],
    allow_headers=["*"],
)

# REPLACED BY LOCAL FILE ----
# @app.get('/api/submarine-cables')
# async def submarine_cables():
#     response = requests.get('https://www.submarinecablemap.com/api/v3/cable/cable-geo.json')
#     return response.json()

@app.get("/api/metar")
async def get_metar_data():
    url = "https://aviationweather.gov/data/cache/metars.cache.csv"
    async with httpx.AsyncClient() as client:
        response = await client.get(url)
        if response.status_code == 200:
            reader = csv.DictReader(io.StringIO(response.text))
            features = []

            for row in reader:
                try:
                    if not row.get("latitude") or not row.get("longitude"):
                        continue

                    lon = float(row["longitude"])
                    lat = float(row["latitude"])

                    # Build a valid GeoJSON Feature for each station
                    feature = {
                        "type": "Feature",
                        "geometry": {
                            "type": "Point",
                            "coordinates": [
                                lon,
                                lat,
                            ],  # Explicitly Longitude, then Latitude
                        },
                        "properties": {
                            "icaoId": row.get("station_id", ""),
                            "name": row.get("station_id", ""),
                            "temp": (
                                float(row["temp_c"])
                                if row.get("temp_c")
                                else 0
                            ),
                            "dewp": (
                                float(row["dewpoint_c"])
                                if row.get("dewpoint_c")
                                else 0
                            ),
                            "wdir": (
                                int(row["wind_dir_degrees"])
                                if row.get("wind_dir_degrees")
                                and row["wind_dir_degrees"].isdigit()
                                else "VRB"
                            ),
                            "wspd": (
                                int(row["wind_speed_kt"])
                                if row.get("wind_speed_kt")
                                else 0
                            ),
                            "altim": (
                                float(row["sea_level_pressure_mb"])
                                if row.get("sea_level_pressure_mb")
                                else 0
                            ),
                            "rawOb": row.get("raw_text", ""),
                            "reportTime": row.get("observation_time", ""),
                        },
                    }
                    features.append(feature)
                except Exception:
                    pass

            # Wrap everything inside a standard GeoJSON FeatureCollection
            return {"type": "FeatureCollection", "features": features}

        return {"type": "FeatureCollection", "features": []}
    
@app.get('/api/gdelt')
async def get_gdelt_data():
    async with httpx.AsyncClient() as client:
        master_url = 'http://data.gdeltproject.org/gdeltv2/lastupdate.txt'
        master_res = await client.get(master_url)
        master_res.raise_for_status()

        first_line = master_res.text.splitlines()[0]
        download_url = first_line.split(" ")[2]

        print(f"Streaming fresh global data block from: {download_url}")
        zip_res = await client.get(download_url)
        zip_res.raise_for_status()

        with zipfile.ZipFile(io.BytesIO(zip_res.content)) as z:
            csv_filename = z.namelist()[0]
            with z.open(csv_filename) as csv_file:
                target_indices = [0, 1, 52, 56, 57, 60]
                clean_headers = ['EventID', 'Date', 'LocationName', 'Latitude', 'Longitude', 'SourceURL']
                    
                df = pd.read_csv(
                    csv_file,
                    sep='\t',
                    header=None,
                    usecols=target_indices,
                    names=clean_headers,
                    dtype={'Date': str}
                )
                df = df.dropna(subset=['Latitude', 'Longitude'])
                geojson_features = []
            for _, row in df.iterrows():
                feature = {
                    "type": "Feature",
                    "geometry": {
                        "type": "Point",
                        "coordinates": [float(row['Longitude']), float(row['Latitude'])]
                    },
                    "properties": {
                        "id": int(row['EventID']),
                        "date": row['Date'],
                        "location": row['LocationName'],
                        "url": row['SourceURL']
                    }
                }
                geojson_features.append(feature)
            
            return {
                "type": "FeatureCollection",
                "timestamp_processed": pd.Timestamp.now().isoformat(),
                "source_package": download_url.split('/')[-1],
                "features": geojson_features
            }