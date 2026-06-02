import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base

# 1. Read the secret connection string from the Docker environment
DATABASE_URL = os.getenv("DATABASE_URL")

# 2. Create the engine (the machine that talks to the database)
engine = create_async_engine(DATABASE_URL, echo=True)

# 3. Create a session maker (the factory that opens temporary doors to read/write data)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

# 4. Create a base class that our database tables will inherit from later
Base = declarative_base()

# 5. A helper function to easily get a database connection when an API route requests it
async def get_db():
    async with AsyncSessionLocal() as session:
        yield session