import asyncio
from celery import Celery
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import update

import models
from database import engine
import rag_engine

# 1. Connect the Prep Cook to the Ticket Wheel (Redis)
celery_app = Celery("tasks", broker="redis://redis:6379/0")

async def async_save_embedding(doc_id: int, text_content: str):
    print(f"\n[BACKGROUND WORKER] Starting AI math for Document ID: {doc_id}...")
    
    # 2. Do the heavy AI math!
    ai_vector = rag_engine.generate_embedding(text_content)
    
    # 3. Silently save the math to the database
    async with AsyncSession(engine) as session:
        await session.execute(
            update(models.SecureDocument)
            .where(models.SecureDocument.id == doc_id)
            .values(embedding=ai_vector)
        )
        await session.commit()
        print(f"[BACKGROUND WORKER] Document ID {doc_id} successfully updated with Vector Math!\n")

@celery_app.task
def process_document_task(doc_id: int, text_content: str):
    """
    This is the actual function Celery runs. Because Celery is synchronous, 
    we use asyncio.run to allow it to talk to our async PostgreSQL database.
    """
    asyncio.run(async_save_embedding(doc_id, text_content))