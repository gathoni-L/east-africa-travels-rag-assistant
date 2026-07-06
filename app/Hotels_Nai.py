import time
import requests
import pandas as pd

URL = "https://overpass-api.de/api/interpreter"

HEADERS = {
    "User-Agent": "TripPlanningAssistant/1.0 (lgathoni20@gmail.com)"
}

# Nairobi bounding box
MIN_LAT = -1.45
MAX_LAT = -1.15
MIN_LON = 36.60
MAX_LON = 37.05

GRID_SIZE = 3

lat_step = (MAX_LAT - MIN_LAT) / GRID_SIZE
lon_step = (MAX_LON - MIN_LON) / GRID_SIZE

hotels = []

for i in range(GRID_SIZE):
    for j in range(GRID_SIZE):

        south = MIN_LAT + i * lat_step
        north = south + lat_step

        west = MIN_LON + j * lon_step
        east = west + lon_step

        print(f"Downloading box ({i+1},{j+1})")

        query = f"""
[out:json][timeout:60];

(
  node["tourism"="hotel"]({south},{west},{north},{east});
  way["tourism"="hotel"]({south},{west},{north},{east});
);

out center tags;
"""

        try:

            response = requests.post(
                URL,
                data=query,
                headers=HEADERS,
                timeout=120
            )

            response.raise_for_status()

            data = response.json()

            for element in data["elements"]:

                tags = element.get("tags", {})

                if element["type"] == "node":
                    lat = element["lat"]
                    lon = element["lon"]
                else:
                    lat = element["center"]["lat"]
                    lon = element["center"]["lon"]

                hotels.append({
                    "osm_id": element["id"],
                    "name": tags.get("name"),
                    "latitude": lat,
                    "longitude": lon,
                    "stars": tags.get("stars"),
                    "phone": tags.get("phone"),
                    "website": tags.get("website"),
                    "address": tags.get("addr:full"),
                    "city": tags.get("addr:city")
                })

            print(f"Found {len(data['elements'])} hotels")

            time.sleep(2)

        except Exception as e:
            print(e)

df = pd.DataFrame(hotels)

df = df.drop_duplicates(subset="osm_id")

print(df.head())

print(f"\nTotal hotels: {len(df)}")

df.to_csv("data/raw/hotels_raw.csv", index=False)

print("Saved!")