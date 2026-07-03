"""
Pytest configuration and fixtures for CSV Report Generator tests.
"""

import os
import sys
import tempfile
from pathlib import Path

import pytest

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.csv_reader import CSVReader, CSVError
from src.data_analyzer import DataAnalyzer
from src.chart_generator import ChartGenerator, is_matplotlib_available
from src.report_writer import ReportWriter


@pytest.fixture
def temp_dir():
    """Create a temporary directory for test files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def sample_csv_file(temp_dir):
    """Create a sample CSV file for testing."""
    csv_path = temp_dir / "sample.csv"
    csv_content = """name,age,salary,department,gender
Alice,30,50000,Engineering,Female
Bob,25,45000,Sales,Male
Charlie,35,60000,Engineering,Male
Diana,28,55000,Marketing,Female
Eve,32,,Engineering,Female
Frank,27,48000,Sales,Male
"""
    csv_path.write_text(csv_content, encoding='utf-8')
    return csv_path


@pytest.fixture
def empty_csv_file(temp_dir):
    """Create an empty CSV file for testing."""
    csv_path = temp_dir / "empty.csv"
    csv_path.write_text("", encoding='utf-8')
    return csv_path


@pytest.fixture
def invalid_csv_file(temp_dir):
    """Create a CSV file with invalid format for testing."""
    csv_path = temp_dir / "invalid.csv"
    csv_content = """name,age
Alice,30
Bob  # Missing comma
Charlie,35,40  # Extra column
"""
    csv_path.write_text(csv_content, encoding='utf-8')
    return csv_path


@pytest.fixture
def csv_with_missing_values(temp_dir):
    """Create a CSV file with missing values for testing."""
    csv_path = temp_dir / "missing_values.csv"
    csv_content = """name,age,salary,department
Alice,30,50000,Engineering
Bob,,45000,Sales
Charlie,35,,Engineering
Diana,28,55000,
Eve,32,60000,Engineering
"""
    csv_path.write_text(csv_content, encoding='utf-8')
    return csv_path


@pytest.fixture
def csv_with_duplicates(temp_dir):
    """Create a CSV file with duplicate rows for testing."""
    csv_path = temp_dir / "duplicates.csv"
    csv_content = """name,age,salary
Alice,30,50000
Bob,25,45000
Charlie,35,60000
Alice,30,50000
Bob,25,45000
Diana,28,55000
"""
    csv_path.write_text(csv_content, encoding='utf-8')
    return csv_path


@pytest.fixture
def csv_numeric_only(temp_dir):
    """Create a CSV file with only numeric columns for testing."""
    csv_path = temp_dir / "numeric.csv"
    csv_content = """temperature,humidity,pressure
25.5,60,1013
26.0,65,1012
24.8,58,1014
27.2,70,1011
"""
    csv_path.write_text(csv_content, encoding='utf-8')
    return csv_path


@pytest.fixture
def csv_categorical_only(temp_dir):
    """Create a CSV file with only categorical columns for testing."""
    csv_path = temp_dir / "categorical.csv"
    csv_content = """product,category,status
Product A,Electronics,Available
Product B,Clothing,Out of Stock
Product C,Electronics,Available
Product D,Home,Available
Product B,Clothing,Out of Stock
"""
    csv_path.write_text(csv_content, encoding='utf-8')
    return csv_path


@pytest.fixture
def single_row_csv(temp_dir):
    """Create a CSV file with only one data row for testing."""
    csv_path = temp_dir / "single_row.csv"
    csv_content = """name,age,salary
Alice,30,50000
"""
    csv_path.write_text(csv_content, encoding='utf-8')
    return csv_path


@pytest.fixture
def single_column_csv(temp_dir):
    """Create a CSV file with only one column for testing."""
    csv_path = temp_dir / "single_column.csv"
    csv_content = """name
Alice
Bob
Charlie
"""
    csv_path.write_text(csv_content, encoding='utf-8')
    return csv_path


@pytest.fixture
def csv_with_special_chars(temp_dir):
    """Create a CSV file with special characters for testing."""
    csv_path = temp_dir / "special_chars.csv"
    csv_content = """name,description,price
Item A,Product with "quotes",19.99
Item B,Product with,comma,29.99
Item C,Product\nwith\nnewlines,39.99
"""
    csv_path.write_text(csv_content, encoding='utf-8')
    return csv_path


def pytest_configure(config):
    """Pytest configuration."""
    config.addinivalue_line("markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')")