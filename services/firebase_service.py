import asyncio
from concurrent.futures import ThreadPoolExecutor
import firebase_admin
from firebase_admin import credentials, firestore
from config import logger
from .utils import haversine_distance

executor = ThreadPoolExecutor(max_workers=3)

# Initialize Firebase
try:
    cred = credentials.Certificate("credentials.json")
    firebase_admin.initialize_app(cred)
    db = firestore.client()
    logger.info("✅ Firebase initialized")
except Exception as e:
    logger.error(f"❌ Firebase init failed: {e}")
    db = None

def get_nearest_pumps_sync(lat: float, lon: float, num_results: int = 3):
    logger.info(f"🔍 Searching pumps near ({lat}, {lon})")
    if not db:
        return None
    try:
        pumps_ref = db.collection("petrol_pumps_123")
        docs = pumps_ref.stream()
        distances = []
        for doc in docs:
            data = doc.to_dict()
            pump_lat = data.get("lat")
            pump_lng = data.get("lng")
            if pump_lat and pump_lng:
                dist = haversine_distance(lat, lon, pump_lat, pump_lng)
                distances.append({
                    "name": data.get("name"),
                    "distance": dist,
                    "amenities": data.get("amenities", []),
                    "address": data.get("address", ""),
                    "lat": pump_lat,
                    "lng": pump_lng
                })
        if distances:
            nearest = sorted(distances, key=lambda x: x["distance"])[:num_results]
            response = "⛽ Nearest Indian Oil Petrol Pumps:\n\n"
            for pump in nearest:
                response += f"• {pump['name']} — {pump['distance']:.2f} km\n"
                if pump.get('address'):
                    response += f"  Address: {pump['address']}\n"
                if pump['amenities']:
                    response += f"  Amenities: {', '.join(pump['amenities'])}\n"
                response += "\n"
            return response
        return None
    except Exception as e:
        logger.error(f"❌ Error: {e}")
        return None

async def get_pumps_along_route(from_location: str, to_location: str):
    logger.info(f"🔍 Searching route: {from_location} to {to_location}")
    if not db:
        return "Database not available."
    try:
        route_key = f"{from_location.lower()} to {to_location.lower()}"
        routes_ref = db.collection("routes")
        docs = routes_ref.stream()
        for doc in docs:
            data = doc.to_dict()
            if data.get("location", "").lower() == route_key:
                pumps = data.get("petrol_pumps", [])[:3]
                if pumps:
                    response = f"Found {len(pumps)} Indian Oil petrol pumps from {from_location} to {to_location}:\n\n"
                    for pump in pumps:
                        response += f"• {pump.get('name', 'Unknown')}\n"
                        if pump.get('address'):
                            response += f"  Address: {pump['address']}\n"
                        if pump.get('amenities'):
                            response += f"  Amenities: {', '.join(pump['amenities'])}\n"
                        response += "\n"
                    return response
        return f"No route found from {from_location} to {to_location}. The route may not be mapped yet."
    except Exception as e:
        logger.error(f"❌ Firebase route error: {e}")
        return "Error searching for route."

async def query_firebase_async(question: str):
    logger.info(f"🔍 Querying Firebase: {question}")
    if not db:
        return None
    try:
        pumps_ref = db.collection("petrol_pumps_123")
        docs = pumps_ref.stream()
        results = []
        question_lower = question.lower()
        for doc in docs:
            data = doc.to_dict()
            name = data.get("name", "").lower()
            amenities_str = " ".join(data.get("amenities", [])).lower()
            if any(word in name or word in amenities_str for word in question_lower.split()):
                results.append({
                    "name": data.get("name"),
                    "amenities": data.get("amenities", []),
                    "address": data.get("address", "")
                })
        if results:
            response = "Found Indian Oil petrol pumps:\n\n"
            for pump in results[:5]:
                response += f"• {pump['name']}\n"
                if pump.get('address'):
                    response += f"  Address: {pump['address']}\n"
                if pump['amenities']:
                    response += f"  Amenities: {', '.join(pump['amenities'])}\n"
                response += "\n"
            return response
        return None
    except Exception as e:
        logger.error(f"❌ Firebase error: {e}")
        return None

