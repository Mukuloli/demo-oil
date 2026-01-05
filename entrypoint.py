import asyncio
import datetime
from livekit import agents
from livekit.agents import AgentSession, RoomInputOptions, inference
from livekit.plugins import noise_cancellation
from livekit.plugins import openai
from config import logger
from assistant import Assistant

async def entrypoint(ctx: agents.JobContext):
    logger.info("🚀 Starting agent session...")
    try:
        llm = inference.LLM(
            model="openai/gpt-5-mini",
            provider="openai",
            extra_kwargs={
                "reasoning_effort": "low"
            }
        )
        tts = openai.TTS(voice="alloy")
        session = AgentSession(
            llm=llm,
            tts=tts,
        )
        await session.start(
            room=ctx.room,
            agent=Assistant(),
            room_input_options=RoomInputOptions(
                noise_cancellation=noise_cancellation.BVC(),
            ),
        )
        logger.info("✅ Session started, generating greeting...")
        h = datetime.datetime.now().hour
        greet = "Good morning" if h < 12 else "Good afternoon" if h < 18 else "Good evening"
        await asyncio.sleep(1)
        h = datetime.datetime.now().hour
        greet = "Good morning" if h < 12 else "Good afternoon" if h < 18 else "Good evening"
        greeting_text = f"{greet}! Nice to meet you. I am your Indian Oil petrol pump assistant that can help you find the nearest petrol pumps. Can you provide your current location and destination location?"
        try:
            await session.say(greeting_text, allow_interruptions=True)
            logger.info("✅ Greeting sent successfully")
        except Exception as e:
            logger.warning(f"⚠️ Could not send greeting: {e}")
        logger.info("✅ Agent session started successfully")
    except Exception as e:
        logger.error(f"❌ Error in entrypoint: {e}", exc_info=True)
        raise

