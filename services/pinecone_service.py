import os
from pinecone import Pinecone
import google.generativeai as genai
from config import logger

PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

try:
    pc = Pinecone(api_key=PINECONE_API_KEY)
    genai.configure(api_key=GOOGLE_API_KEY)
    index = pc.Index("petrol-pump-india-oil")
    stats = index.describe_index_stats()
    logger.info(f"✅ Pinecone initialized - Total vectors: {stats['total_vector_count']}")
except Exception as e:
    logger.error(f"❌ Pinecone init failed: {e}")
    index = None

def query_pinecone_sync(question: str):
    logger.info(f"🔍 Querying Pinecone: {question}")
    if not index:
        logger.error("❌ Pinecone not available")
        return None
    try:
        query_embedding = genai.embed_content(
            model="models/embedding-001",
            content=question,
            task_type="retrieval_query"
        )["embedding"]
        res = index.query(
            vector=query_embedding,
            top_k=5,
            include_metadata=True,
        )
        matches = res.get("matches") if isinstance(res, dict) else getattr(res, "matches", [])
        logger.info(f"📊 Pinecone returned {len(matches)} matches")
        context = []
        for m in matches:
            score = m["score"] if isinstance(m, dict) else getattr(m, "score", 0.0)
            md = m.get("metadata", {}) if isinstance(m, dict) else getattr(m, "metadata", {}) or {}
            text = (md.get("text") or md.get("page_content") or md.get("content") or md.get("chunk") or md.get("data") or "")
            logger.info(f"  - Match: score={score:.4f}, metadata_keys={list(md.keys())}, text_length={len(text)}")
            if score >= 0.3 and text:
                context.append(text)
            elif score >= 0.3:
                logger.warning(f"  ⚠️ Match has good score but no text. Full metadata: {md}")
        if context:
            logger.info(f"✅ Returning {len(context)} context items")
            return "\n\n".join(context)
        logger.warning("⚠️ No usable Pinecone matches")
        if matches:
            first_match = matches[0]
            md = first_match.get("metadata", {}) if isinstance(first_match, dict) else getattr(first_match, "metadata", {})
            logger.warning(f"First match metadata keys: {list(md.keys())}")
            logger.warning(f"First match metadata sample: {str(md)[:200]}")
        return None
    except Exception as e:
        logger.error(f"❌ Pinecone error: {e}", exc_info=True)
        return None

