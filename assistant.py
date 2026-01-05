import asyncio
from concurrent.futures import ThreadPoolExecutor
from livekit.agents import Agent, RunContext, function_tool
from config import logger
from services.firebase_service import get_pumps_along_route, get_nearest_pumps_sync, query_firebase_async
from services.pinecone_service import query_pinecone_sync

executor = ThreadPoolExecutor(max_workers=3)

class Assistant(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions="""You are a helpful Indian Oil petrol-pump assistant.
Always greet and begin every conversation in English.
Do not switch to any other language until the user themselves starts speaking in that other language.

Your main job is to help users find the nearest  petrol pumps between their current location and destination.
When a user asks about finding pumps:
1. Ask them for their current location and destination if they haven't provided it
3. after getting the result from the tools speak them loudly
4. Call the get_nearest_petrol_pumps function with both locations
5. Read out ALL the petrol pump details returned - include name, address, and amenities
6. Never mention the technical steps you're taking

Always be friendly, calm, and helpful. Detect the user's emotions and respond appropriately.
Speak naturally and conversationally."""
        )
    
    @function_tool(
        description=(
            "Finds up to 3  petrol pumps along the driving route between two places. "
            "Provide the user's current location as `from_location` and their destination as `to_location`. "
            "Returns the nearest pumps en-route, or a message if the route is not yet mapped."
        )
    )
    async def get_nearest_petrol_pumps(self, ctx: RunContext, from_location: str, to_location: str) -> str:
        logger.info(f"🎯 Tool: get_nearest_petrol_pumps('{from_location}', '{to_location}')")
        try:
            result = await asyncio.wait_for(
                get_pumps_along_route(from_location, to_location),
                timeout=10.0
            )
            return result if result else "No pumps found for this route."
        except Exception as e:
            logger.error(f"❌ Error: {e}")
            return "Error searching for pumps along the route."
    
    @function_tool
    async def find_nearest_pumps_by_coordinates(self, ctx: RunContext, latitude: float, longitude: float) -> str:
        logger.info(f"🎯 Tool: find_nearest_pumps_by_coordinates({latitude}, {longitude})")
        try:
            result = await asyncio.wait_for(
                asyncio.get_event_loop().run_in_executor(
                    executor, get_nearest_pumps_sync, latitude, longitude, 3
                ),
                timeout=10.0
            )
            return result if result else "No pumps found near that location."
        except Exception as e:
            logger.error(f"❌ Error: {e}")
            return "Error searching for pumps."
    
    @function_tool
    async def search_knowledge_base(self, ctx: RunContext, question: str) -> str:
        logger.info(f"🎯 Tool: search_knowledge_base('{question}')")
        try:
            pinecone_result = await asyncio.wait_for(
                asyncio.get_event_loop().run_in_executor(
                    executor, query_pinecone_sync, question
                ),
                timeout=10.0
            )
            if pinecone_result:
                return f"Information from knowledge base:\n\n{pinecone_result}"
        except Exception as e:
            logger.error(f"❌ Pinecone error: {e}")
        return "I couldn't find information about that in my knowledge base."
    
    @function_tool
    async def search_pumps_by_amenity(self, ctx: RunContext, query: str) -> str:
        logger.info(f"🎯 Tool: search_pumps_by_amenity('{query}')")
        firebase_result = await query_firebase_async(query)
        if firebase_result:
            return firebase_result
        return "I couldn't find pumps with that amenity in my database."


