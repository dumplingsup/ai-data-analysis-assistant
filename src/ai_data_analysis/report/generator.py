"""Report generation and export."""

from typing import Optional, Dict, Any
import pandas as pd
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from ..llm_config import create_analysis_llm, create_llm


def create_analysis_chain(llm=None):
    """
    Create data analysis chain.

    Args:
        llm: Optional LLM instance. If None, creates DeepSeek LLM

    Returns:
        Chain for data analysis (LCEL Runnable)
    """
    if llm is None:
        llm = create_analysis_llm()

    prompt = PromptTemplate(
        template="""Analyze the following data and generate an insight report.

Data:
{data}

Please analyze:
1. Overall data trends
2. Key findings
3. Anomalies or highlights
4. Recommendations

Report:""",
        input_variables=["data"]
    )

    chain = prompt | llm | StrOutputParser()
    return chain


def generate_analysis(
    data: pd.DataFrame,
    llm=None
) -> str:
    """
    Generate analysis insights from data.

    Args:
        data: DataFrame to analyze
        llm: Optional LLM instance

    Returns:
        Analysis text
    """
    chain = create_analysis_chain(llm)
    analysis = chain.invoke({"data": data.to_string()})
    return analysis


def export_report(
    data: pd.DataFrame,
    chart_html: str,
    analysis: str,
    format: str = "html"
) -> str:
    """
    Export analysis report.

    Args:
        data: DataFrame containing query results
        chart_html: HTML string of chart
        analysis: Analysis text
        format: Output format (html, markdown, json)

    Returns:
        Report content as string
    """
    if format == "html":
        return _export_html_report(data, chart_html, analysis)
    elif format == "markdown":
        return _export_markdown_report(data, chart_html, analysis)
    elif format == "json":
        return _export_json_report(data, analysis)
    else:
        raise ValueError(f"Unsupported format: {format}")


def _export_html_report(
    data: pd.DataFrame,
    chart_html: str,
    analysis: str
) -> str:
    """Export HTML format report."""
    html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Data Analysis Report</title>
    <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
            margin: 40px;
            background: #f5f5f5;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 40px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #333;
            border-bottom: 2px solid #007bff;
            padding-bottom: 10px;
        }}
        h2 {{
            color: #555;
            margin-top: 30px;
        }}
        .chart {{
            margin: 20px 0;
            text-align: center;
        }}
        .analysis {{
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            border-left: 4px solid #007bff;
        }}
        .analysis pre {{
            white-space: pre-wrap;
            font-family: inherit;
        }}
        .data-preview {{
            margin-top: 30px;
            overflow-x: auto;
        }}
        table {{
            border-collapse: collapse;
            width: 100%;
        }}
        th, td {{
            border: 1px solid #ddd;
            padding: 12px;
            text-align: left;
        }}
        th {{
            background: #007bff;
            color: white;
        }}
        tr:nth-child(even) {{
            background: #f8f9fa;
        }}
        tr:hover {{
            background: #e9ecef;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>Data Analysis Report</h1>
        <div class="chart">
            {chart_html}
        </div>
        <div class="analysis">
            <h2>Analysis Insights</h2>
            <pre>{analysis}</pre>
        </div>
        <div class="data-preview">
            <h2>Data Preview</h2>
            {data.to_html(index=False, classes='data-table')}
        </div>
    </div>
</body>
</html>"""
    return html


def _export_markdown_report(
    data: pd.DataFrame,
    chart_html: str,
    analysis: str
) -> str:
    """Export Markdown format report."""
    md = f"""# Data Analysis Report

## Visualization Chart

{chart_html}

## Analysis Insights

{analysis}

## Data Preview

{data.to_markdown(index=False)}
"""
    return md


def _export_json_report(
    data: pd.DataFrame,
    analysis: str
) -> str:
    """Export JSON format report."""
    import json
    report = {
        "analysis": analysis,
        "data": data.to_dict(orient="records"),
        "columns": data.columns.tolist()
    }
    return json.dumps(report, indent=2, default=str)


def generate_full_report(
    data: pd.DataFrame,
    chart_html: str,
    question: str,
    sql: str,
    export_format: str = "html",
    llm=None
) -> str:
    """
    Generate complete analysis report.

    Args:
        data: DataFrame containing query results
        chart_html: HTML string of chart
        question: Original question
        sql: Generated SQL
        export_format: Output format
        llm: Optional LLM instance

    Returns:
        Complete report content
    """
    # Generate analysis
    analysis = generate_analysis(data, llm)

    # Add metadata to analysis
    full_analysis = f"""Question: {question}
SQL Query: {sql}

{analysis}"""

    # Export report
    report = export_report(data, chart_html, full_analysis, export_format)
    return report
