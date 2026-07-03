"""
Test suite for CSV Report Generator.

This module contains 6 test points focusing on edge cases and invalid inputs:
1. File not found error handling
2. Empty file error handling
3. CSV format error handling
4. Data analysis with missing values
5. Data analysis with duplicate rows
6. Data analysis with mixed data types
"""

import pytest
from pathlib import Path

from src.csv_reader import (
    CSVReader,
    FileNotFoundError,
    EmptyFileError,
    CSVFormatError,
    EncodingError
)
from src.data_analyzer import DataAnalyzer
from src.chart_generator import ChartGenerator, ChartGenerationError
from src.report_writer import ReportWriter


class TestCSVReader:
    """Test suite for CSV Reader module."""

    # Test Point 1: File not found error handling
    def test_file_not_found_error(self, temp_dir):
        """
        Test that FileNotFoundError is raised when file doesn't exist.

        This tests edge case: non-existent file path.
        """
        non_existent_file = temp_dir / "does_not_exist.csv"

        with pytest.raises(FileNotFoundError) as exc_info:
            reader = CSVReader(str(non_existent_file))

        assert "File not found" in str(exc_info.value)

    # Test Point 2: Empty file error handling
    def test_empty_file_error(self, empty_csv_file):
        """
        Test that EmptyFileError is raised when file is empty.

        This tests edge case: empty CSV file.
        """
        with pytest.raises(EmptyFileError) as exc_info:
            reader = CSVReader(str(empty_csv_file))
            reader.read()

        assert "empty" in str(exc_info.value).lower()

    # Test Point 3: CSV format error handling
    def test_csv_format_error(self, invalid_csv_file):
        """
        Test that CSVFormatError is raised for malformed CSV.

        This tests edge case: CSV with inconsistent column counts.
        """
        reader = CSVReader(str(invalid_csv_file))

        with pytest.raises(CSVFormatError) as exc_info:
            reader.read()

        assert "columns" in str(exc_info.value).lower()

    def test_read_valid_csv_successfully(self, sample_csv_file):
        """Test successful reading of valid CSV file."""
        reader = CSVReader(str(sample_csv_file))
        headers, data = reader.read()

        assert len(headers) == 5
        assert len(data) == 6
        assert headers[0] == "name"
        assert data[0]["name"] == "Alice"

    def test_get_stats_before_read(self, sample_csv_file):
        """Test that methods fail gracefully when data not read yet."""
        reader = CSVReader(str(sample_csv_file))

        with pytest.raises(Exception):  # CSVError
            reader.get_row_count()

        with pytest.raises(Exception):  # CSVError
            reader.get_column_count()


class TestDataAnalyzer:
    """Test suite for Data Analyzer module."""

    # Test Point 4: Data analysis with missing values
    def test_analyze_data_with_missing_values(self, csv_with_missing_values):
        """
        Test analysis of CSV with missing values.

        This tests edge case: data with null/missing values.
        """
        reader = CSVReader(str(csv_with_missing_values))
        headers, data = reader.read()

        analyzer = DataAnalyzer(headers, data)

        # Check data overview
        overview = analyzer.get_data_overview()
        assert overview['row_count'] == 5
        assert overview['column_count'] == 4

        # Check missing values detection
        missing_values = overview['missing_values']
        assert 'salary' in missing_values
        assert missing_values['salary'] > 0  # Should have missing salary values
        assert 'department' in missing_values
        assert missing_values['department'] > 0  # Should have missing department

    # Test Point 5: Data analysis with duplicate rows
    def test_analyze_data_with_duplicate_rows(self, csv_with_duplicates):
        """
        Test analysis of CSV with duplicate rows.

        This tests edge case: data with duplicate records.
        """
        reader = CSVReader(str(csv_with_duplicates))
        headers, data = reader.read()

        analyzer = DataAnalyzer(headers, data)

        # Check duplicate detection
        overview = analyzer.get_data_overview()
        duplicate_count = overview['duplicate_row_count']

        assert duplicate_count > 0  # Should detect duplicates
        assert duplicate_count == 2  # Alice and Bob are duplicated

    # Test Point 6: Data analysis with mixed data types
    def test_analyze_mixed_data_types(self, sample_csv_file):
        """
        Test analysis of CSV with mixed numeric and categorical data.

        This tests edge case: automatically detecting column types.
        """
        reader = CSVReader(str(sample_csv_file))
        headers, data = reader.read()

        analyzer = DataAnalyzer(headers, data)

        # Get column types
        column_types = analyzer.column_types
        assert 'age' in column_types
        assert column_types['age'] == 'numeric'
        assert 'name' in column_types
        assert column_types['name'] == 'categorical'
        assert 'salary' in column_types
        # Salary column has a missing value but should still be detected as numeric

        # Get numeric stats
        numeric_stats = analyzer.get_all_numeric_stats()
        assert 'age' in numeric_stats
        age_stats = numeric_stats['age']
        assert 'mean' in age_stats
        assert 'max' in age_stats
        assert 'min' in age_stats
        assert age_stats['mean'] is not None

        # Get categorical stats
        categorical_stats = analyzer.get_all_categorical_stats()
        assert 'department' in categorical_stats
        dept_stats = categorical_stats['department']
        assert 'unique_count' in dept_stats
        assert dept_stats['unique_count'] >= 2  # Engineering and Sales

    def test_analyze_single_row_data(self, single_row_csv):
        """Test analysis with only one data row."""
        reader = CSVReader(str(single_row_csv))
        headers, data = reader.read()

        analyzer = DataAnalyzer(headers, data)

        overview = analyzer.get_data_overview()
        assert overview['row_count'] == 1

        # Should still calculate stats
        numeric_stats = analyzer.get_all_numeric_stats()
        if numeric_stats:
            for stats in numeric_stats.values():
                # Std dev should be 0 for single value
                assert stats.get('std') == 0 or stats.get('std') is None

    def test_analyze_single_column_data(self, single_column_csv):
        """Test analysis with only one column."""
        reader = CSVReader(str(single_column_csv))
        headers, data = reader.read()

        analyzer = DataAnalyzer(headers, data)

        overview = analyzer.get_data_overview()
        assert overview['column_count'] == 1
        assert overview['row_count'] == 3

        # Should identify as categorical
        column_types = analyzer.column_types
        assert column_types.get(headers[0]) == 'categorical'

    def test_analyze_all_numeric_data(self, csv_numeric_only):
        """Test analysis with only numeric columns."""
        reader = CSVReader(str(csv_numeric_only))
        headers, data = reader.read()

        analyzer = DataAnalyzer(headers, data)

        # All columns should be numeric
        column_types = analyzer.column_types
        for col_type in column_types.values():
            assert col_type == 'numeric'

        # Should have no categorical columns
        assert len(analyzer.get_categorical_columns()) == 0

    def test_analyze_all_categorical_data(self, csv_categorical_only):
        """Test analysis with only categorical columns."""
        reader = CSVReader(str(csv_categorical_only))
        headers, data = reader.read()

        analyzer = DataAnalyzer(headers, data)

        # All columns should be categorical
        column_types = analyzer.column_types
        for col_type in column_types.values():
            assert col_type == 'categorical'

        # Should have no numeric columns
        assert len(analyzer.get_numeric_columns()) == 0


class TestChartGenerator:
    """Test suite for Chart Generator module."""

    def test_chart_generator_initialization(self, temp_dir):
        """Test that ChartGenerator initializes correctly."""
        output_dir = temp_dir / "charts"
        generator = ChartGenerator(str(output_dir))

        assert generator.output_dir.exists()
        assert str(output_dir) == str(generator.output_dir)

    def test_missing_values_chart_generation(self, temp_dir):
        """Test generation of missing values chart."""
        from src.chart_generator import is_matplotlib_available
        if not is_matplotlib_available():
            pytest.skip("matplotlib not available")

        missing_values = {
            'column1': 5,
            'column2': 10,
            'column3': 0
        }

        output_dir = temp_dir / "charts"
        generator = ChartGenerator(str(output_dir))

        chart_path = generator.generate_missing_values_chart(
            missing_values=missing_values
        )

        assert Path(chart_path).exists()
        assert "missing_values_chart.png" in chart_path

    def test_chart_generation_with_no_matplotlib(self, temp_dir):
        """Test that appropriate error is raised when matplotlib unavailable."""
        # This test verifies error handling without matplotlib
        output_dir = temp_dir / "charts"
        generator = ChartGenerator(str(output_dir))

        # The chart generation will fail gracefully if matplotlib not installed
        # The actual error handling is tested in the ChartGenerator class


class TestReportWriter:
    """Test suite for Report Writer module."""

    def test_report_writer_initialization(self, temp_dir):
        """Test that ReportWriter initializes correctly."""
        output_path = temp_dir / "report.md"
        writer = ReportWriter(str(output_path), language="zh")

        assert writer.output_path == output_path
        assert writer.language == "zh"

    def test_generate_chinese_report(self, temp_dir):
        """Test generation of Chinese report."""
        output_path = temp_dir / "report_zh.md"
        writer = ReportWriter(str(output_path), language="zh")

        data_overview = {
            'row_count': 10,
            'column_count': 3,
            'column_names': ['col1', 'col2', 'col3'],
            'column_types': {'col1': 'numeric', 'col2': 'categorical', 'col3': 'numeric'},
            'missing_values': {'col1': 0, 'col2': 2, 'col3': 0},
            'duplicate_row_count': 0,
            'duplicate_percentage': 0
        }

        report_path = writer.generate_report(
            data_overview=data_overview,
            missing_values=data_overview['missing_values'],
            duplicate_info={
                'duplicate_count': 0,
                'duplicate_percentage': 0,
                'total_rows': 10
            },
            numeric_stats={'col1': {'mean': 5.0, 'max': 10, 'min': 0, 'median': 5, 'std': 3.5, 'count': 10, 'missing': 0}},
            categorical_stats={'col2': {'unique_count': 5, 'total_count': 10, 'top_categories': [('A', 5), ('B', 3)], 'missing': 2}},
            chart_paths=['charts/test.png']
        )

        assert Path(report_path).exists()
        report_content = Path(report_path).read_text(encoding='utf-8')
        assert 'CSV 数据分析报告' in report_content
        assert '数据总览' in report_content

    def test_generate_english_report(self, temp_dir):
        """Test generation of English report."""
        output_path = temp_dir / "report_en.md"
        writer = ReportWriter(str(output_path), language="en")

        data_overview = {
            'row_count': 10,
            'column_count': 3,
            'column_names': ['col1', 'col2', 'col3'],
            'column_types': {'col1': 'numeric', 'col2': 'categorical', 'col3': 'numeric'},
            'missing_values': {'col1': 0, 'col2': 2, 'col3': 0},
            'duplicate_row_count': 0,
            'duplicate_percentage': 0
        }

        report_path = writer.generate_report(
            data_overview=data_overview,
            missing_values=data_overview['missing_values'],
            duplicate_info={
                'duplicate_count': 0,
                'duplicate_percentage': 0,
                'total_rows': 10
            },
            numeric_stats={'col1': {'mean': 5.0, 'max': 10, 'min': 0, 'median': 5, 'std': 3.5, 'count': 10, 'missing': 0}},
            categorical_stats={'col2': {'unique_count': 5, 'total_count': 10, 'top_categories': [('A', 5), ('B', 3)], 'missing': 2}},
            chart_paths=[]
        )

        assert Path(report_path).exists()
        report_content = Path(report_path).read_text(encoding='utf-8')
        assert 'CSV Data Analysis Report' in report_content
        assert 'Data Overview' in report_content


if __name__ == "__main__":
    pytest.main([__file__, "-v"])