"""Database connection and management."""

from typing import List, Dict, Optional
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from langchain_community.utilities import SQLDatabase


def connect_database(db_url: str) -> SQLDatabase:
    """
    Connect to database.

    Args:
        db_url: Database connection string.
            MySQL: mysql+pymysql://user:password@host:3306/database
            PostgreSQL: postgresql://user:password@host:5432/database
            SQLite: sqlite:///./test.db

    Returns:
        SQLDatabase instance
    """
    engine = create_engine(db_url)
    db = SQLDatabase(engine=engine)
    return db


def validate_sql(sql: str) -> bool:
    """
    Validate SQL statement for safety.
    Only allows SELECT statements.

    Args:
        sql: SQL statement to validate

    Returns:
        True if valid, False otherwise
    """
    sql_upper = sql.strip().upper()

    # Only allow SELECT statements
    if not sql_upper.startswith("SELECT"):
        return False

    # Block dangerous keywords
    dangerous_keywords = ["DROP", "DELETE", "INSERT", "UPDATE", "ALTER", "TRUNCATE", "CREATE"]
    for keyword in dangerous_keywords:
        if keyword in sql_upper:
            return False

    return True


def execute_sql(db: SQLDatabase, sql: str) -> List[Dict]:
    """
    Execute SQL and return results.

    Args:
        db: SQLDatabase instance
        sql: SQL statement to execute

    Returns:
        List of dictionaries containing query results

    Raises:
        ValueError: If SQL statement is not allowed
        Exception: If SQL execution fails
    """
    try:
        # Safety validation: only allow SELECT statements
        if not validate_sql(sql):
            raise ValueError("Only SELECT statements are allowed")

        with db.engine.connect() as conn:
            result = conn.execute(text(sql))
            columns = result.keys()
            rows = result.fetchall()
            return [dict(zip(columns, row)) for row in rows]
    except Exception as e:
        raise Exception(f"SQL execution failed: {str(e)}")


def get_table_info(db: SQLDatabase, table_names: Optional[List[str]] = None) -> str:
    """
    Get database table information.

    Args:
        db: SQLDatabase instance
        table_names: Optional list of table names to get info for

    Returns:
        String containing table schema information
    """
    return db.get_table_info(table_names)


def test_connection(db_url: str) -> bool:
    """
    Test database connection.

    Args:
        db_url: Database connection string

    Returns:
        True if connection successful, False otherwise
    """
    try:
        db = connect_database(db_url)
        # Try to get table info to verify connection
        db.get_table_info()
        return True
    except Exception:
        return False
