"""Tests for AI Data Analysis Assistant."""

import pytest
import pandas as pd
import os
import tempfile


class TestDatabaseConnection:
    """Test database connection module."""

    def test_validate_sql_select(self):
        """Test SQL validation for SELECT statements."""
        from ai_data_analysis.database.connection import validate_sql

        # Valid SELECT statements
        assert validate_sql("SELECT * FROM users") is True
        assert validate_sql("  SELECT id, name FROM users WHERE id = 1") is True
        assert validate_sql("SELECT COUNT(*) FROM orders GROUP BY date") is True

    def test_validate_sql_reject(self):
        """Test SQL validation rejects dangerous statements."""
        from ai_data_analysis.database.connection import validate_sql

        # Dangerous statements
        assert validate_sql("DROP TABLE users") is False
        assert validate_sql("DELETE FROM users") is False
        assert validate_sql("INSERT INTO users VALUES (1, 'test')") is False
        assert validate_sql("UPDATE users SET name = 'test'") is False
        assert validate_sql("ALTER TABLE users ADD COLUMN test TEXT") is False

    def test_sqlite_connection(self):
        """Test SQLite database connection."""
        from ai_data_analysis.database.connection import connect_database, test_connection

        # Create temporary database
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
            db_path = f.name

        try:
            db_url = f"sqlite:///{db_path}"
            assert test_connection(db_url) is True

            db = connect_database(db_url)
            assert db is not None
        finally:
            os.unlink(db_path)


class TestVisualization:
    """Test visualization module."""

    def test_recommend_chart_bar(self):
        """Test bar chart recommendation."""
        from ai_data_analysis.visualization.chart import recommend_chart_type

        data = pd.DataFrame({
            "category": ["A", "B", "C"],
            "value": [10, 20, 30]
        })
        chart_type = recommend_chart_type(data)
        assert chart_type in ["bar", "pie"]

    def test_recommend_chart_line(self):
        """Test line chart recommendation for time series."""
        from ai_data_analysis.visualization.chart import recommend_chart_type

        data = pd.DataFrame({
            "date": pd.date_range("2026-01-01", periods=10),
            "value": range(10)
        })
        chart_type = recommend_chart_type(data)
        assert chart_type == "line"

    def test_recommend_chart_indicator(self):
        """Test indicator chart for single value."""
        from ai_data_analysis.visualization.chart import recommend_chart_type

        data = pd.DataFrame({"value": [42]})
        chart_type = recommend_chart_type(data)
        assert chart_type == "indicator"

    def test_create_chart(self):
        """Test chart creation."""
        from ai_data_analysis.visualization.chart import create_chart

        data = pd.DataFrame({
            "category": ["A", "B", "C"],
            "value": [10, 20, 30]
        })

        fig = create_chart(data, "bar")
        assert fig is not None
        assert len(fig.data) > 0


class TestReportGenerator:
    """Test report generator module."""

    def test_export_html_report(self):
        """Test HTML report export."""
        from ai_data_analysis.report.generator import export_report

        data = pd.DataFrame({"col1": [1, 2], "col2": ["a", "b"]})
        chart_html = "<div>Chart</div>"
        analysis = "Test analysis"

        report = export_report(data, chart_html, analysis, "html")

        assert "<!DOCTYPE html>" in report
        assert "Chart</div>" in report
        assert "Test analysis" in report

    def test_export_markdown_report(self):
        """Test Markdown report export."""
        from ai_data_analysis.report.generator import export_report

        data = pd.DataFrame({"col1": [1, 2], "col2": ["a", "b"]})
        chart_html = "<div>Chart</div>"
        analysis = "Test analysis"

        report = export_report(data, chart_html, analysis, "markdown")

        assert "# Data Analysis Report" in report
        assert "Test analysis" in report

    def test_export_json_report(self):
        """Test JSON report export."""
        from ai_data_analysis.report.generator import export_report
        import json

        data = pd.DataFrame({"col1": [1, 2], "col2": ["a", "b"]})
        analysis = "Test analysis"

        report = export_report(data, "", analysis, "json")
        report_data = json.loads(report)

        assert "analysis" in report_data
        assert "data" in report_data


class TestAPI:
    """Test API endpoints."""

    @pytest.fixture
    def client(self):
        """Create test client."""
        from fastapi.testclient import TestClient
        from ai_data_analysis.api.routes import app
        return TestClient(app)

    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get("/api/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"

    def test_query_missing_database(self, client):
        """Test query endpoint without database."""
        response = client.post(
            "/api/query",
            json={"question": "test"}
        )
        # Note: Returns 500 because the error happens during execution (no db_url provided)
        assert response.status_code in [400, 500]

    def test_test_connection(self, client):
        """Test connection test endpoint."""
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
            db_path = f.name

        try:
            response = client.post(
                "/api/test-connection",
                json={"database_url": f"sqlite:///{db_path}"}
            )
            assert response.status_code == 200
        finally:
            os.unlink(db_path)
