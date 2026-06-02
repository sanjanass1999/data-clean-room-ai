from pydantic import BaseModel, Field
from datetime import datetime

# 1. The Base Blueprint (Shared fields)
class DocumentBase(BaseModel):
    title: str = Field(..., min_length=3, description="The title of the document")
    content: str = Field(..., min_length=10, description="The actual text content")
    contains_pii: bool = Field(default=False, description="Flag for Personally Identifiable Information")

# 2. The Input Schema (What the user is allowed to send us)
class DocumentCreate(DocumentBase):
    pass
    # Notice we do NOT include 'is_cleared_for_ai' here. 
    # That is an internal security decision, not something a user gets to decide!

# 3. The Output Schema (What we safely return back to the user)
class DocumentResponse(DocumentBase):
    id: int
    is_cleared_for_ai: bool
    created_at: datetime

    # This tells Pydantic to translate our SQLAlchemy database model into JSON
    class Config:
        from_attributes = True

class SearchQuery(BaseModel):
    """The schema for a user asking a question."""
    query: str