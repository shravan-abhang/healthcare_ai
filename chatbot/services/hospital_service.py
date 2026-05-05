import requests
import logging

logger = logging.getLogger(__name__)

class HospitalService:
    def get_nearby_hospitals(self, lat, lon, radius=5000):
        """
        Fetches hospitals from OpenStreetMap using Overpass API.
        """
        url = "https://overpass-api.de/api/interpreter"
        query = f"""
        [out:json];
        (
          node["amenity"="hospital"](around:{radius},{lat},{lon});
          way["amenity"="hospital"](around:{radius},{lat},{lon});
          relation["amenity"="hospital"](around:{radius},{lat},{lon});
        );
        out center;
        """
        try:
            response = requests.get(url, params={"data": query}, timeout=10)
            if response.status_code != 200:
                return []
            
            data = response.json()
            hospitals = []
            
            for element in data.get("elements", []):
                tags = element.get("tags", {})
                h_lat = element.get("lat") or element.get("center", {}).get("lat")
                h_lon = element.get("lon") or element.get("center", {}).get("lon")
                
                if not h_lat or not h_lon:
                    continue
                
                distance_data = self.get_road_distance(lat, lon, h_lat, h_lon)
                
                hospitals.append({
                    "id": element.get("id"),
                    "name": tags.get("name", "Unknown Hospital"),
                    "lat": h_lat,
                    "lon": h_lon,
                    "address": tags.get("addr:full") or tags.get("addr:street", ""),
                    "phone": tags.get("phone") or tags.get("contact:phone", "N/A"),
                    "distance": distance_data.get("distance", 0),
                    "duration": distance_data.get("duration", 0),
                })
            
            # Sort by distance
            hospitals.sort(key=lambda x: x["distance"])
            return hospitals[:10]
            
        except Exception as e:
            logger.exception(f"Error fetching hospitals: {e}")
            return []

    def get_road_distance(self, lat1, lon1, lat2, lon2):
        """
        Calculates road distance and duration using OSRM.
        """
        url = f"http://router.project-osrm.org/route/v1/driving/{lon1},{lat1};{lon2},{lat2}?overview=false"
        try:
            res = requests.get(url, timeout=5)
            if res.status_code == 200:
                data = res.json()
                route = data["routes"][0]
                return {
                    "distance": round(route["distance"] / 1000, 2), # km
                    "duration": round(route["duration"] / 60, 1) # minutes
                }
        except:
            pass
        return {"distance": 0, "duration": 0}
