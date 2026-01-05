import logging
from dotenv import load_dotenv

load_dotenv(".env")

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# Suppress overly verbose warnings from LiveKit plugins
logging.getLogger("livekit.plugins.google").setLevel(logging.ERROR)

