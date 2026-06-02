from langchain_core.prompts import PromptTemplate
from langchain_community.llms.fake import FakeListLLM

# 1. The Blueprint
MOCK_SNOWFLAKE_SCHEMA = """
Table: audience_segments
Columns:
- user_id (VARCHAR)
- age_group (VARCHAR)
- total_spend (DECIMAL)
- last_active_date (DATE)
"""

# 2. The Strict Instructions 
sql_prompt = PromptTemplate(
    input_variables=["user_question", "schema"],
    template="""
    You are an expert Snowflake Data Warehouse Architect.
    Your job is to translate the user's English question into a valid Snowflake SQL query.
    
    DATABASE SCHEMA:
    {schema}
    
    USER QUESTION: {user_question}
    
    RULES:
    1. Return ONLY the raw SQL query. Do not explain yourself.
    2. Always use uppercase for SQL keywords (SELECT, FROM, WHERE).
    3. Do NOT wrap the output in markdown or code blocks.
    
    SNOWFLAKE SQL QUERY:
    """
)

# 3. The Head Chef (The LLM)
dummy_ai_response = ["SELECT COUNT(user_id) FROM audience_segments WHERE age_group = '18-24' AND total_spend > 100;"]
llm = FakeListLLM(responses=dummy_ai_response)

# --- THIS IS THE NEW FUNCTION THAT REPLACES THE OLD ONE ---
def generate_sql_query(user_question: str) -> str:
    """
    1. Builds the strict instructions.
    2. Sends them to the AI.
    3. Returns the raw SQL.
    """
    chain = sql_prompt | llm
    
    final_sql = chain.invoke({
        "user_question": user_question,
        "schema": MOCK_SNOWFLAKE_SCHEMA
    })
    
    return final_sql