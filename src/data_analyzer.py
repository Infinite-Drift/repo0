"""
Data Analyzer Module

Provides functionality for statistical analysis of CSV data including
data overview, numeric column statistics, and categorical column statistics.
"""

import math
from collections import Counter, defaultdict
from typing import Any, Dict, List, Tuple

# Type definitions
NumericStats = Dict[str, Any]
CategoricalStats = Dict[str, Any]
DataOverview = Dict[str, Any]


class DataAnalyzer:
    """
    Performs statistical analysis on CSV data.

    Provides methods for data overview, numeric column statistics,
    and categorical column statistics.
    """

    def __init__(self, headers: List[str], data: List[Dict[str, str]]):
        """
        Initialize the DataAnalyzer with headers and data.

        Args:
            headers: List of column names
            data: List of dictionaries mapping column names to values

        Raises:
            ValueError: If headers and data are inconsistent
        """
        self.headers = headers
        self.raw_data = data
        self.column_types: Dict[str, str] = {}
        self.missing_values: Dict[str, int] = {}
        self._analyze_column_types()

    def _analyze_column_types(self) -> None:
        """
        Analyze and determine the data type for each column.

        Columns are classified as:
        - 'numeric': values can be parsed as numbers (int or float)
        - 'categorical': text/categorical data
        """
        self.column_types = {}
        self.missing_values = {}

        for col in self.headers:
            numeric_count = 0
            categorical_count = 0
            missing_count = 0
            total_rows = 0

            for row in self.raw_data:
                value = row.get(col, '').strip()

                # Check for missing/empty values
                if not value or value.lower() in ['', 'null', 'none', 'na', 'n/a', '-']:
                    missing_count += 1
                    total_rows += 1
                    continue

                total_rows += 1

                # Try to parse as numeric
                is_numeric = self._is_numeric(value)
                if is_numeric:
                    numeric_count += 1
                else:
                    categorical_count += 1

            # Determine column type (80% threshold for numeric)
            if total_rows > 0:
                numeric_ratio = numeric_count / (total_rows - missing_count) if (total_rows - missing_count) > 0 else 0
                if numeric_ratio >= 0.8 and (total_rows - missing_count) > 0:
                    self.column_types[col] = 'numeric'
                else:
                    self.column_types[col] = 'categorical'

                self.missing_values[col] = missing_count
            else:
                self.column_types[col] = 'categorical'
                self.missing_values[col] = total_rows  # all rows are missing

    @staticmethod
    def _is_numeric(value: str) -> bool:
        """
        Check if a string value can be parsed as a number.

        Args:
            value: String value to check

        Returns:
            True if value is numeric, False otherwise
        """
        value = value.strip()
        try:
            # Try to parse as int first
            int(value)
            return True
        except ValueError:
            try:
                # Try to parse as float
                float(value)
                return True
            except ValueError:
                return False

    def _parse_numeric(self, value: str) -> float:
        """
        Parse a string value as a float.

        Args:
            value: String value to parse

        Returns:
            Parsed float value

        Raises:
            ValueError: If value cannot be parsed as numeric
        """
        value = value.strip()
        if not value or value.lower() in ['', 'null', 'none', 'na', 'n/a', '-']:
            raise ValueError("Empty or null value")
        try:
            return float(value)
        except ValueError as e:
            raise ValueError(f"Cannot parse '{value}' as numeric") from e

    def get_data_overview(self) -> DataOverview:
        """
        Get a comprehensive overview of the dataset.

        Returns:
            Dictionary containing:
            - row_count: Number of data rows
            - column_count: Number of columns
            - column_names: List of column names
            - column_types: Dict mapping column names to their types
            - missing_values: Dict mapping column names to missing value counts
            - duplicate_row_count: Number of duplicate rows
            - duplicate_percentage: Percentage of duplicate rows
        """
        # Count duplicate rows
        row_signatures = []
        for row in self.raw_data:
            signature = tuple(sorted((k, v) for k, v in row.items()))
            row_signatures.append(signature)

        signature_counts = Counter(row_signatures)
        duplicate_count = sum(count - 1 for count in signature_counts.values() if count > 1)

        return {
            'row_count': len(self.raw_data),
            'column_count': len(self.headers),
            'column_names': self.headers.copy(),
            'column_types': self.column_types.copy(),
            'missing_values': self.missing_values.copy(),
            'duplicate_row_count': duplicate_count,
            'duplicate_percentage': (duplicate_count / len(self.raw_data) * 100) if self.raw_data else 0
        }

    def get_numeric_column_stats(self, column: str) -> NumericStats:
        """
        Calculate statistical metrics for a numeric column.

        Args:
            column: Name of the numeric column

        Returns:
            Dictionary containing:
            - mean: Average value
            - max: Maximum value
            - min: Minimum value
            - median: Median value
            - std: Standard deviation
            - count: Number of valid numeric values
            - missing: Number of missing values

        Raises:
            ValueError: If column is not numeric or doesn't exist
        """
        if column not in self.headers:
            raise ValueError(f"Column '{column}' does not exist")

        if self.column_types.get(column) != 'numeric':
            raise ValueError(f"Column '{column}' is not numeric (type: {self.column_types.get(column)})")

        # Collect numeric values
        values = []
        for row in self.raw_data:
            value = row.get(column, '').strip()
            if value and value.lower() not in ['', 'null', 'none', 'na', 'n/a', '-']:
                try:
                    values.append(self._parse_numeric(value))
                except ValueError:
                    # Skip invalid numeric values
                    continue

        if not values:
            return {
                'mean': None,
                'max': None,
                'min': None,
                'median': None,
                'std': None,
                'count': 0,
                'missing': self.missing_values.get(column, 0)
            }

        # Calculate statistics
        mean_val = sum(values) / len(values)
        max_val = max(values)
        min_val = min(values)
        median_val = self._calculate_median(values)
        std_val = self._calculate_std(values, mean_val)

        return {
            'mean': round(mean_val, 4) if mean_val is not None else None,
            'max': round(max_val, 4) if max_val is not None else None,
            'min': round(min_val, 4) if min_val is not None else None,
            'median': round(median_val, 4) if median_val is not None else None,
            'std': round(std_val, 4) if std_val is not None else None,
            'count': len(values),
            'missing': self.missing_values.get(column, 0)
        }

    @staticmethod
    def _calculate_median(values: List[float]) -> float:
        """
        Calculate the median of a list of values.

        Args:
            values: List of numeric values

        Returns:
            Median value
        """
        sorted_values = sorted(values)
        n = len(sorted_values)

        if n == 0:
            return 0.0
        elif n % 2 == 0:
            # Even number of values: average of two middle values
            mid1 = sorted_values[n // 2 - 1]
            mid2 = sorted_values[n // 2]
            return (mid1 + mid2) / 2
        else:
            # Odd number of values: middle value
            return sorted_values[n // 2]

    @staticmethod
    def _calculate_std(values: List[float], mean: float) -> float:
        """
        Calculate the standard deviation of a list of values.

        Args:
            values: List of numeric values
            mean: Pre-calculated mean of the values

        Returns:
            Standard deviation
        """
        if len(values) <= 1:
            return 0.0

        variance = sum((x - mean) ** 2 for x in values) / (len(values) - 1)
        return math.sqrt(variance)

    def get_categorical_column_stats(self, column: str, top_n: int = 10) -> CategoricalStats:
        """
        Calculate frequency statistics for a categorical column.

        Args:
            column: Name of the categorical column
            top_n: Number of top categories to return

        Returns:
            Dictionary containing:
            - unique_count: Number of unique values
            - total_count: Total number of non-missing values
            - top_categories: List of (value, count) tuples for top N categories
            - frequency: Full frequency dict (value -> count)
            - missing: Number of missing values

        Raises:
            ValueError: If column doesn't exist
        """
        if column not in self.headers:
            raise ValueError(f"Column '{column}' does not exist")

        # Count frequencies
        frequency = Counter()
        for row in self.raw_data:
            value = row.get(column, '').strip()
            if value and value.lower() not in ['', 'null', 'none', 'na', 'n/a', '-']:
                frequency[value] += 1

        # Get top N categories
        top_categories = frequency.most_common(top_n)

        return {
            'unique_count': len(frequency),
            'total_count': sum(frequency.values()),
            'top_categories': top_categories,
            'frequency': dict(frequency),
            'missing': self.missing_values.get(column, 0)
        }

    def get_all_numeric_stats(self) -> Dict[str, NumericStats]:
        """
        Get statistics for all numeric columns.

        Returns:
            Dictionary mapping column names to their statistics
        """
        numeric_columns = [col for col, col_type in self.column_types.items() if col_type == 'numeric']
        return {col: self.get_numeric_column_stats(col) for col in numeric_columns}

    def get_all_categorical_stats(self, top_n: int = 10) -> Dict[str, CategoricalStats]:
        """
        Get statistics for all categorical columns.

        Args:
            top_n: Number of top categories to return per column

        Returns:
            Dictionary mapping column names to their statistics
        """
        categorical_columns = [col for col, col_type in self.column_types.items() if col_type == 'categorical']
        return {col: self.get_categorical_column_stats(col, top_n) for col in categorical_columns}

    def get_numeric_columns(self) -> List[str]:
        """
        Get list of numeric column names.

        Returns:
            List of column names that are numeric
        """
        return [col for col, col_type in self.column_types.items() if col_type == 'numeric']

    def get_categorical_columns(self) -> List[str]:
        """
        Get list of categorical column names.

        Returns:
            List of column names that are categorical
        """
        return [col for col, col_type in self.column_types.items() if col_type == 'categorical']


def analyze_data(headers: List[str], data: List[Dict[str, str]]) -> DataAnalyzer:
    """
    Convenience function to create a DataAnalyzer instance.

    Args:
        headers: List of column names
        data: List of dictionaries mapping column names to values

    Returns:
        DataAnalyzer instance ready for analysis
    """
    return DataAnalyzer(headers, data)