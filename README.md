# AI Data Analysis Assistant

Natural language-driven data analysis and visualization platform.

## Features

- **Text-to-SQL Query**: Convert natural language questions to SQL queries
- **Chart Visualization**: Automatically generate and recommend chart types
- **Report Generation**: Export analysis reports in HTML, Markdown, or JSON
- **Multi-Database Support**: MySQL, PostgreSQL, SQLite

## Requirements

- Python 3.10+
- Poetry
- OpenAI API Key

## Installation

1. Clone the repository:
```bash
git clone https://github.com/dumplingsup/ai-data-analysis-assistant.git
cd ai-data-analysis-assistant
```

2. Install Poetry (if not already installed):
```bash
curl -sSL https://install.python-poetry.org | python3 -
```

3. Install dependencies:
```bash
poetry install
```

4. Configure environment:
```bash
cp .env.example .env
# Edit .env and add your OpenAI API key
```

## Usage

### Streamlit Web Interface

```bash
poetry run streamlit run src/ai_data_analysis/app.py
```

### FastAPI Backend

```bash
poetry run uvicorn ai_data_analysis.api.routes:app --host 0.0.0.0 --port 8000
```

### API Endpoints

- `POST /api/query` - Text-to-SQL query
- `POST /api/analyze` - Data analysis and visualization
- `POST /api/report` - Generate complete report
- `POST /api/test-connection` - Test database connection
- `GET /api/health` - Health check

## Example Usage

### 1. Natural Language Query

```python
from ai_data_analysis.database.connection import connect_database
from ai_data_analysis.text_to_sql.query import query_to_sql

db = connect_database("sqlite:///./test.db")
response = query_to_sql("Show me top 10 products by sales", db)
print(response["result"])  # Generated SQL
```

### 2. Generate Chart

```python
import pandas as pd
from ai_data_analysis.visualization.chart import recommend_chart_type, create_chart

data = pd.DataFrame({"product": ["A", "B", "C"], "sales": [100, 200, 150]})
chart_type = recommend_chart_type(data)
fig = create_chart(data, chart_type)
fig.show()
```

### 3. Export Report

```python
from ai_data_analysis.report.generator import generate_full_report

report = generate_full_report(
    data=df,
    chart_html=chart_html,
    question="Top products by sales",
    sql="SELECT * FROM products",
    export_format="html"
)
```

## Project Structure

```
ai-data-analysis-assistant/
├── src/
│   └── ai_data_analysis/
│       ├── __init__.py
│       ├── database/
│       │   └── connection.py
│       ├── text_to_sql/
│       │   └── query.py
│       ├── visualization/
│       │   └── chart.py
│       ├── report/
│       │   └── generator.py
│       ├── api/
│       │   └── routes.py
│       └── app.py
├── tests/
├── examples/
├── docs/
├── pyproject.toml
└── README.md
```

## Docker Deployment

```bash
# Build image
docker build -t ai-data-analysis-assistant .

# Run container
docker run -p 8000:8000 -p 8501:8501 ai-data-analysis-assistant
```

## Development

### Run Tests

```bash
poetry run pytest tests/ -v
```

### Code Formatting

```bash
poetry run black src/ tests/
poetry run ruff check src/ tests/
```

### Type Checking

```bash
poetry run mypy src/
```

## License

MIT

## Author

Developer <dev@example.com>

## Repository

github.com/dumplingsup
