"""Text-to-SQL conversion using LangChain."""

from typing import Optional, Dict, Any, List
from langchain_community.utilities import SQLDatabase
from langchain_experimental.sql import SQLDatabaseChain
from langchain_core.prompts import PromptTemplate
from ..llm_config import create_sql_llm, create_llm


# Custom prompt template for SQL generation
SQL_PROMPT = PromptTemplate(
    template="""You are a SQL expert. Please convert the user's natural language question into SQL query based on the database structure.

Database table structure:
{table_info}

User question: {question}

Requirements:
1. Return only SQL statement, no explanation
2. Use standard SQL syntax
3. Only generate SELECT statements
4. If the question cannot be answered with SQL, return "Unable to answer"

SQL statement:""",
    input_variables=["table_info", "question"]
)


def create_sql_chain(
    db: SQLDatabase,
    llm=None,
    verbose: bool = True
):
    """
    Create SQL query chain.

    Args:
        db: SQLDatabase instance
        llm: Optional LLM instance. If None, creates DeepSeek LLM
        verbose: Enable verbose output

    Returns:
        SQLDatabaseChain instance
    """
    if llm is None:
        llm = create_sql_llm()

    db_chain = SQLDatabaseChain.from_llm(
        llm=llm,
        database=db,
        verbose=verbose,
        return_intermediate_steps=True,
        max_value_length=10000  # Limit returned data length
    )
    return db_chain


def create_custom_sql_chain(
    db: SQLDatabase,
    llm=None,
    verbose: bool = True
):
    """
    Create SQL query chain with custom prompt.

    Args:
        db: SQLDatabase instance
        llm: Optional LLM instance
        verbose: Enable verbose output

    Returns:
        SQLDatabaseChain instance with custom prompt
    """
    if llm is None:
        llm = create_sql_llm()

    db_chain = SQLDatabaseChain.from_llm(
        llm=llm,
        database=db,
        verbose=verbose,
        return_intermediate_steps=True,
        max_value_length=10000
    )
    return db_chain


def query_to_sql(
    question: str,
    db: SQLDatabase,
    llm=None
) -> Dict[str, Any]:
    """
    Convert natural language question to SQL.

    Args:
        question: Natural language question
        db: SQLDatabase instance
        llm: Optional LLM instance

    Returns:
        Dictionary containing SQL and metadata
    """
    chain = create_sql_chain(db, llm)
    response = chain({"query": question})
    return response


def get_query_result(
    question: str,
    db: SQLDatabase,
    llm=None
) -> Dict[str, Any]:
    """
    Execute natural language query and return results.

    Args:
        question: Natural language question
        db: SQLDatabase instance
        llm: Optional LLM instance

    Returns:
        Dictionary containing question, SQL, and results
    """
    from .connection import execute_sql

    # Generate SQL from question
    response = query_to_sql(question, db, llm)
    sql = response.get("result", "")

    # Execute SQL
    results = execute_sql(db, sql)

    return {
        "question": question,
        "sql": sql,
        "data": results
    }
