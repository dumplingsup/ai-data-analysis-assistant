"""Chart generation and visualization."""

from typing import Optional, Literal, Dict
import pandas as pd
import plotly.express as px
from plotly.graph_objects import Figure


ChartType = Literal["bar", "line", "scatter", "pie", "indicator", "auto"]


def recommend_chart_type(data: pd.DataFrame) -> ChartType:
    """
    Recommend chart type based on data characteristics.

    Args:
        data: DataFrame containing query results

    Returns:
        Recommended chart type string
    """
    num_cols = data.select_dtypes(include=['number']).columns.tolist()
    cat_cols = data.select_dtypes(include=['object', 'category']).columns.tolist()
    date_cols = data.select_dtypes(include=['datetime', 'datetime64']).columns.tolist()

    # Single value - use indicator
    if len(data) == 1 and len(num_cols) >= 1:
        return "indicator"

    # Time series data - use line chart
    if len(date_cols) >= 1 and len(num_cols) >= 1:
        return "line"

    # One numeric, one categorical - use bar chart
    if len(num_cols) == 1 and len(cat_cols) == 1:
        return "bar"

    # Two or more numeric columns - use scatter plot
    if len(num_cols) >= 2:
        return "scatter"

    # One numeric, no categorical - use line chart (trends)
    if len(num_cols) == 1 and len(cat_cols) == 0:
        return "line"

    # Categorical with values - use pie chart
    if len(cat_cols) >= 1 and len(num_cols) >= 1:
        return "pie"

    # Default to bar chart
    return "bar"


def create_chart(
    data: pd.DataFrame,
    chart_type: ChartType = "auto",
    x_col: Optional[str] = None,
    y_col: Optional[str] = None,
    title: Optional[str] = None
) -> Figure:
    """
    Generate Plotly chart.

    Args:
        data: DataFrame containing data
        chart_type: Type of chart to create
        x_col: Optional column name for x-axis
        y_col: Optional column name for y-axis
        title: Optional chart title

    Returns:
        Plotly Figure object
    """
    # Auto-detect chart type if not specified
    if chart_type == "auto":
        chart_type = recommend_chart_type(data)

    # Get column names if not specified
    columns = data.columns.tolist()
    if len(columns) >= 2:
        if x_col is None:
            x_col = columns[0]
        if y_col is None:
            y_col = columns[1]
    elif len(columns) == 1:
        if x_col is None:
            x_col = columns[0]
        y_col = columns[0]

    # Set default title
    if title is None:
        title = f"{y_col} by {x_col}" if x_col != y_col else f"{y_col} Chart"

    # Create chart based on type
    if chart_type == "bar":
        fig = px.bar(data, x=x_col, y=y_col, title=title)

    elif chart_type == "line":
        fig = px.line(data, x=x_col, y=y_col, title=title)

    elif chart_type == "scatter":
        fig = px.scatter(data, x=x_col, y=y_col, title=title)

    elif chart_type == "pie":
        fig = px.pie(data, names=x_col, values=y_col, title=title)

    elif chart_type == "indicator":
        value = data.iloc[0, 0] if len(data) > 0 else 0
        fig = px.indicator(
            value=value,
            mode="number+delta",
            title=title if title else "Key Metric"
        )

    else:
        # Fallback to bar chart
        fig = px.bar(data, x=x_col, y=y_col, title=title)

    # Update layout for consistent sizing
    fig.update_layout(
        height=400,
        width=700,
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )

    return fig


def create_charts_from_query(
    data: pd.DataFrame,
    chart_type: ChartType = "auto"
) -> Dict[str, Figure]:
    """
    Create multiple charts from query data.

    Args:
        data: DataFrame containing query results
        chart_type: Primary chart type

    Returns:
        Dictionary of chart name to Figure
    """
    charts = {}

    # Create primary chart
    charts["primary"] = create_chart(data, chart_type)

    # Create additional views if data supports it
    num_cols = data.select_dtypes(include=['number']).columns.tolist()

    if len(num_cols) >= 2:
        # Create correlation scatter plot
        charts["correlation"] = px.scatter(
            data,
            x=num_cols[0],
            y=num_cols[1],
            title=f"{num_cols[1]} vs {num_cols[0]}"
        )

    return charts


def chart_to_html(fig: Figure) -> str:
    """
    Convert Plotly figure to HTML.

    Args:
        fig: Plotly Figure object

    Returns:
        HTML string representation of chart
    """
    return fig.to_html(full_html=False, include_plotlyjs='cdn')
