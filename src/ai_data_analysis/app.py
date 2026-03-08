"""Streamlit frontend for AI Data Analysis Assistant."""

import streamlit as st
import pandas as pd
from typing import Optional

# Page configuration
st.set_page_config(
    page_title="AI Data Analysis Assistant",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("AI Data Analysis Assistant")
st.markdown("Natural language-driven data analysis and visualization platform")


# Sidebar for database configuration
with st.sidebar:
    st.header("Database Configuration")

    db_type = st.selectbox(
        "Database Type",
        ["MySQL", "PostgreSQL", "SQLite"]
    )

    if db_type == "MySQL":
        host = st.text_input("Host", value="localhost")
        port = st.number_input("Port", value=3306)
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        database = st.text_input("Database")
        db_url = f"mysql+pymysql://{username}:{password}@{host}:{port}/{database}"

    elif db_type == "PostgreSQL":
        host = st.text_input("Host", value="localhost")
        port = st.number_input("Port", value=5432)
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        database = st.text_input("Database")
        db_url = f"postgresql://{username}:{password}@{host}:{port}/{database}"

    else:  # SQLite
        db_path = st.text_input("Database Path", value="./test.db")
        db_url = f"sqlite:///{db_path}"

    # Test connection button
    if st.button("Test Connection"):
        try:
            from ai_data_analysis.database.connection import test_connection
            if test_connection(db_url):
                st.success("Connection successful!")
            else:
                st.error("Connection failed")
        except Exception as e:
            st.error(f"Connection error: {str(e)}")

    st.divider()

    # API mode toggle
    api_mode = st.checkbox("Use API Mode", value=False)
    if api_mode:
        api_url = st.text_input("API URL", value="http://localhost:8000")


# Main content area
tab1, tab2, tab3 = st.tabs(["Query", "Visualization", "Report"])

with tab1:
    st.header("Natural Language Query")

    question = st.text_area(
        "Enter your question in natural language:",
        placeholder="e.g., Show me the top 10 products by sales",
        height=100
    )

    if st.button("Run Query", type="primary"):
        if question:
            with st.spinner("Generating SQL and executing query..."):
                try:
                    from ai_data_analysis.database.connection import connect_database, execute_sql
                    from ai_data_analysis.text_to_sql.query import query_to_sql

                    db = connect_database(db_url)
                    response = query_to_sql(question, db)

                    sql = response.get("result", "")
                    data = response.get("intermediate_steps", [])

                    # Display generated SQL
                    st.subheader("Generated SQL")
                    st.code(sql, language="sql")

                    # Display results
                    if data:
                        st.subheader("Query Results")
                        df = pd.DataFrame(data)
                        st.dataframe(df, use_container_width=True)

                        # Store data for other tabs
                        st.session_state["query_data"] = df
                        st.session_state["query_sql"] = sql

                except Exception as e:
                    st.error(f"Query error: {str(e)}")
        else:
            st.warning("Please enter a question")


with tab2:
    st.header("Data Visualization")

    # Check if there's query data
    if "query_data" in st.session_state:
        df = st.session_state["query_data"]

        # Chart type selection
        col1, col2 = st.columns(2)
        with col1:
            chart_type = st.selectbox(
                "Chart Type",
                ["auto", "bar", "line", "scatter", "pie", "indicator"]
            )

        with col2:
            # Column selection for custom charts
            columns = df.columns.tolist()
            x_col = st.selectbox("X Column", columns, key="x_col")
            y_col = st.selectbox("Y Column", columns, key="y_col")

        if st.button("Generate Chart", type="primary"):
            try:
                from ai_data_analysis.visualization.chart import (
                    recommend_chart_type,
                    create_chart,
                    chart_to_html
                )

                # Determine chart type
                if chart_type == "auto":
                    chart_type = recommend_chart_type(df)

                # Create chart
                fig = create_chart(df, chart_type, x_col, y_col)

                # Display chart
                st.plotly_chart(fig, use_container_width=True)

                # Store chart for report
                st.session_state["chart_html"] = chart_to_html(fig)
                st.session_state["chart_type"] = chart_type

            except Exception as e:
                st.error(f"Chart generation error: {str(e)}")

        # Data preview
        with st.expander("View Data"):
            st.dataframe(df, use_container_width=True)

    else:
        st.info("Please run a query first to visualize data")


with tab3:
    st.header("Report Generation")

    # Check if there's data for report
    if "query_data" in st.session_state:
        df = st.session_state["query_data"]
        sql = st.session_state.get("query_sql", "")

        # Report format selection
        export_format = st.selectbox(
            "Export Format",
            ["html", "markdown", "json"]
        )

        if st.button("Generate Report", type="primary"):
            with st.spinner("Generating analysis report..."):
                try:
                    from ai_data_analysis.report.generator import generate_full_report
                    from ai_data_analysis.visualization.chart import create_chart, chart_to_html, recommend_chart_type

                    # Generate chart if not exists
                    if "chart_html" not in st.session_state:
                        chart_type = recommend_chart_type(df)
                        fig = create_chart(df, chart_type)
                        chart_html = chart_to_html(fig)
                    else:
                        chart_html = st.session_state["chart_html"]

                    # Generate report
                    report = generate_full_report(
                        data=df,
                        chart_html=chart_html,
                        question=question if "question" in locals() else "Data Analysis",
                        sql=sql,
                        export_format=export_format
                    )

                    # Display report
                    if export_format == "html":
                        st.components.v1.html(report, height=600)
                    elif export_format == "markdown":
                        st.markdown(report)
                    else:
                        st.code(report, language="json")

                    # Download button
                    st.download_button(
                        label="Download Report",
                        data=report,
                        file_name=f"analysis_report.{export_format[:3]}",
                        mime=f"text/{export_format}"
                    )

                except Exception as e:
                    st.error(f"Report generation error: {str(e)}")

    else:
        st.info("Please run a query first to generate a report")


# Footer
st.divider()
st.caption("AI Data Analysis Assistant v0.1.0 | Powered by LangChain & Plotly")
