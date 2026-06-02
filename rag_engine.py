import math
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.prompts import PromptTemplate

# 1. Boot up the AI Model
print("Loading the AI Embedding Model... (This might take a few seconds)")
embedding_model = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

def generate_embedding(text_content: str) -> list[float]:
    """Translates text into an AI Vector Embedding."""
    if not text_content:
        return []
    vector = embedding_model.embed_query(text_content)
    return vector

def calculate_similarity(vec1: list[float], vec2: list[float]) -> float:
    """Calculates how close two ideas are mathematically."""
    dot_product = sum(a * b for a, b in zip(vec1, vec2))
    mag1 = math.sqrt(sum(a * a for a in vec1))
    mag2 = math.sqrt(sum(b * b for b in vec2))
    
    if mag1 * mag2 == 0:
        return 0
    return dot_product / (mag1 * mag2)

def build_rag_prompt(user_query: str, document_content: str) -> str:
    """Constructs the final strict prompt to send to the LLM."""
    template = """
    You are a secure, BFSI-grade Enterprise AI Assistant. 
    You must answer the user's question using ONLY the provided Context. 
    If the Context does not contain the answer, you must say: "I cannot answer this based on the available data."
    
    Context from Database:
    {context}
    
    User Question: {question}
    
    Final Answer:
    """
    
    prompt = PromptTemplate(template=template, input_variables=["context", "question"])
    return prompt.format(context=document_content, question=user_query)