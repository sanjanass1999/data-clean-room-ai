from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import hashlib
import redis

from database import engine, get_db
import models
import schemas
import security
import tasks
import sql_engine

# --- HIRE THE MASTER CHEF ---
# This imports the AI brain we just built
import rag_engine 

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(models.Base.metadata.create_all)
    yield

app = FastAPI(title="Data Clean Room API (AI Powered)", lifespan=lifespan)

@app.get("/")
async def health_check():
    return {
        "status": "success", 
        "message": "AI-Powered FastAPI is running perfectly!"
    }

@app.post("/documents/upload", response_model=schemas.DocumentResponse)
async def upload_secure_document(doc_in: schemas.DocumentCreate, db: AsyncSession = Depends(get_db)):
    """
    Upload a document instantly, and pass the heavy AI math to a background worker.
    """
    print("Security Bouncer scanning for PII...")
    safe_content = security.redact_and_hash_pii(doc_in.content)
    
    # 1. Create the database row instantly WITHOUT the AI math
    new_doc = models.SecureDocument(
        title=doc_in.title,
        content=safe_content, 
        contains_pii=doc_in.contains_pii,
        embedding=None  # <-- Empty! The worker will fill this later.
    )
    
    # 2. Save the "empty" document to generate a database ID
    db.add(new_doc)
    await db.commit()
    await db.refresh(new_doc)
    new_doc.is_cleared_for_ai = not new_doc.contains_pii
    
    # 3. HAND THE TICKET TO THE PREP COOK
    # We use `.delay()` to send it to Redis. This happens instantly!
    combined_text = f"Title: {doc_in.title}. Content: {safe_content}"
    tasks.process_document_task.delay(new_doc.id, combined_text)
    
    # 4. Instantly reply to the user!
    return new_doc
    # Add this to the very bottom of main.py
@app.post("/documents/search")
async def search_documents(search_in: schemas.SearchQuery, db: AsyncSession = Depends(get_db)):
    """
    Semantic Search: Ask a question and find the most relevant document using AI math.
    """
    # 1. Turn the user's question into 384 numbers
    print(f"Translating question into math: '{search_in.query}'")
    query_vector = rag_engine.generate_embedding(search_in.query)
    
    # 2. Go to the database and pull out ALL documents
    result = await db.execute(select(models.SecureDocument))
    all_docs = result.scalars().all()
    
    # 3. Calculate the math to find the absolute closest match
    best_doc = None
    highest_score = -1.0
    
    for doc in all_docs:
        if doc.embedding: # Make sure the document actually has AI numbers
            score = rag_engine.calculate_similarity(query_vector, doc.embedding)
            if score > highest_score:
                highest_score = score
                best_doc = doc
                
    # 4. If the database is empty
    if not best_doc:
        return {"message": "The Data Clean Room is empty. Please upload a document first."}
        
    # 5. Build the final prompt for the LLM (THIS WAS MISSING!)
    final_llm_prompt = rag_engine.build_rag_prompt(
        user_query=search_in.query, 
        document_content=best_doc.content
    )
        
    # 6. Hand the fully packaged payload back!
    return {
        "match_score_percentage": round(highest_score * 100, 2),
        "document_found": best_doc.title,
        "llm_instruction_payload": final_llm_prompt
    }
from pydantic import BaseModel
class LoginData(BaseModel):
    username: str
    role: str = "executive"

@app.post("/auth/login")
async def login_for_access_token(user: LoginData):
    """
    Simulates a login. Trades a username for a cryptographic JWT.
    """
    # Create a token containing the user's identity and permissions (RBAC)
    token = security.create_jwt_token({"sub": user.username, "role": user.role})
    return {"access_token": token, "token_type": "bearer"}
# A tiny schema just for this specific route
class AnalyticsQuery(BaseModel):
    question: str

# Connect to Redis Database 1 for query caching (DB 0 is used by Celery)
redis_cache = redis.Redis(host='redis', port=6379, db=1, decode_responses=True)

@app.post("/analytics/ask")
@app.post("/analytics/ask")
async def ask_database_in_english(query_in: AnalyticsQuery, current_user: dict = Depends(security.verify_jwt)):
    """
    Text-to-SQL Engine with SHA-256 Caching for Cost-Optimized Execution.
    """
    print(f"🔒 Authenticated User '{current_user['sub']}' (Role: {current_user['role']}) is running analytics.")
    print(f"Received English query: '{query_in.question}'")
    
    
    # 1. Deduplication: Hash the question to create a unique cache key
    question_hash = hashlib.sha256(query_in.question.strip().lower().encode()).hexdigest()
    
    # 2. Check the Cache
    cached_sql = redis_cache.get(question_hash)
    if cached_sql:
        print(f"💰 CACHE HIT! Query match found for hash {question_hash[:8]}. Skipping LLM.")
        return {
            "status": "success (cached)",
            "english_question": query_in.question,
            "snowflake_query": cached_sql
        }
    
    # 3. Cache Miss: Invoke the AI Engine
    print("🧠 CACHE MISS. Compiling prompt and routing to LLM...")
    generated_sql = sql_engine.generate_sql_query(query_in.question)
    
    # 4. Populate Cache: Store the query pair for 24 hours (86400 seconds)
    redis_cache.setex(question_hash, 86400, generated_sql)
    
    return {
        "status": "success (generated)",
        "english_question": query_in.question,
        "snowflake_query": generated_sql
    }

