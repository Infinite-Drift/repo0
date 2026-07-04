"""
Custom Exception Classes

This module contains all custom exception classes for the CSV Report Generator.
"""


class CSVAnalysisError(Exception):
    """Base exception for CSV analysis errors."""
    pass


# CSV Reading Exceptions
class CSVError(CSVAnalysisError):
    """Base exception for CSV-related errors."""
    pass


class FileNotFoundError(CSVError):
    """Raised when the specified CSV file does not exist."""
    pass


class EmptyFileError(CSVError):
    """Raised when the CSV file is empty."""
    pass


class CSVFormatError(CSVError):
    """Raised when the CSV file has invalid format."""
    pass


class EncodingError(CSVError):
    """Raised when the file encoding cannot be determined or read."""
    pass


# Chart Generation Exceptions
class ChartGenerationError(CSVAnalysisError):
    """Raised when chart generation fails."""
    pass


# Other Exceptions
class DataAnalysisError(CSVAnalysisError):
    """Raised when data analysis fails."""
    pass


class ReportGenerationError(CSVAnalysisError):
    """Raised when report generation fails."""
    pass


class InvalidConfigError(CSVAnalysisError):
    """Raised when configuration is invalid."""
    pass