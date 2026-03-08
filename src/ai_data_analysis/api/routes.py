"""FastAPI API routes."""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import pandas as pd

from ..database.connection import connect_database, execute_sql, test_connection
from ..text_to_sql.query import create_sql_chain, query_to_sql
from ..visualization.chart import recommend_chart_type, create_chart, chart_to_html
from ..report.generator import generate_full_report


app = FastAPI(
    title="AI Data Analysis Assistant",
    description="Natural language-driven data analysis and visualization platform",
    version="0.1.0"
)


# Request/Response Models
class QueryRequest(BaseModel):
    question: str
    database_url: Optional[str] = None


class QueryResponse(BaseModel):
    question: str
    sql: str
    data: List[Dict[str, Any]]


class AnalysisRequest(BaseModel):
    sql: str
    chart_type: Optional[str] = "auto"
    database_url: Optional[str] = None


class AnalysisResponse(BaseModel):
    data: List[Dict[str, Any]]
    chart_html: str
    chart_type: str


class ReportRequest(BaseModel):
    question: str
    export_format: Optional[str] = "html"
    database_url: Optional[str] = None


class ReportResponse(BaseModel):
    report: str
    format: str


class ConnectionTestRequest(BaseModel):
    database_url: str


class ConnectionTestResponse(BaseModel):
    success: bool
    message: str


# API Endpoints
@app.post("/api/query")
async def query_to_sql_endpoint(request: QueryRequest) -> QueryResponse:
    """
    Text-to-SQL query endpoint.
    Converts natural language question to SQL and executes it.
    """
    try:
        if not request.database_url:
            raise HTTPException(status_code=400, detail="database_url is required")

        # Connect to database
        db = connect_database(request.database_url)

        # Generate SQL and execute
        response = query_to_sql(request.question, db)

        return QueryResponse(
            question=request.question,
            sql=response.get("result", ""),
            data=response.get("intermediate_steps", [])
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/analyze")
async def analyze_data_endpoint(request: AnalysisRequest) -> AnalysisResponse:
    """
    Data analysis and visualization endpoint.
    Executes SQL and generates visualization chart.
    """
    try:
        if not request.database_url:
            raise HTTPException(status_code=400, detail="database_url is required")

        # Connect to database
        db = connect_database(request.database_url)

        # Execute SQL
        data = execute_sql(db, request.sql)
        df = pd.DataFrame(data)

        # Generate chart
        chart_type = request.chart_type if request.chart_type != "auto" else recommend_chart_type(df)
        fig = create_chart(df, chart_type)

        return AnalysisResponse(
            data=data,
            chart_html=chart_to_html(fig),
            chart_type=chart_type
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/report")
async def generate_report_endpoint(request: ReportRequest) -> ReportResponse:
    """
    Generate complete analysis report.
    Includes query, visualization, and analysis insights.
    """
    try:
        if not request.database_url:
            raise HTTPException(status_code=400, detail="database_url is required")

        # Connect to database
        db = connect_database(request.database_url)

        # Generate SQL from question
        query_response = query_to_sql(request.question, db)
        sql = query_response.get("result", "")
        data_list = query_response.get("intermediate_steps", [])

        # Convert to DataFrame
        df = pd.DataFrame(data_list)

        # Generate chart
        chart_type = recommend_chart_type(df)
        fig = create_chart(df, chart_type)
        chart_html = chart_to_html(fig)

        # Generate full report
        report = generate_full_report(
            data=df,
            chart_html=chart_html,
            question=request.question,
            sql=sql,
            export_format=request.export_format
        )

        return ReportResponse(
            report=report,
            format=request.export_format
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/test-connection")
async def test_connection_endpoint(request: ConnectionTestRequest) -> ConnectionTestResponse:
    """
    Test database connection.
    """
    try:
        success = test_connection(request.database_url)
        return ConnectionTestResponse(
            success=success,
            message="Connection successful" if success else "Connection failed"
        )
    except Exception as e:
        return ConnectionTestResponse(
            success=False,
            message=str(e)
        )


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "version": "0.1.0"}


@app.get("/tables")
async def get_tables(database_url: str):
    """Get list of tables in database."""
    try:
        db = connect_database(database_url)
        tables = db.get_table_names()
        return {"tables": tables}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/table-info")
async def get_table_info(database_url: str, tables: Optional[List[str]] = None):
    """Get table schema information."""
    try:
        db = connect_database(database_url)
        info = db.get_table_info(tables)
        return {"table_info": info}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
