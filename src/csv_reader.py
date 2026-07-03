"""
CSV File Reader Module

Provides functionality for reading and validating CSV files with proper
error handling for various edge cases.
"""

import csv
import os
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Custom exceptions for CSV reading errors


class CSVError(Exception):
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


class CSVReader:
    """
    Handles reading and validating CSV files with robust error handling.

    Supports multiple encoding formats and provides detailed error messages
    for debugging purposes.
    """

    # Common encodings to try when reading CSV files
    COMMON_ENCODINGS = ['utf-8', 'utf-8-sig', 'gbk', 'gb2312', 'gb18030', 'latin-1']

    def __init__(self, filepath: str):
        """
        Initialize the CSVReader with a file path.

        Args:
            filepath: Path to the CSV file to read

        Raises:
            FileNotFoundError: If the file does not exist
        """
        self.filepath = Path(filepath)
        self._validate_file_exists()

        self.data: List[Dict[str, str]] = []
        self.headers: List[str] = []
        self._encoding: Optional[str] = None

    def _validate_file_exists(self) -> None:
        """
        Validate that the file exists and is accessible.

        Raises:
            FileNotFoundError: If the file does not exist
            CSVError: If the path is not a file
        """
        if not self.filepath.exists():
            raise FileNotFoundError(f"File not found: {self.filepath.absolute()}")

        if not self.filepath.is_file():
            raise CSVError(f"Path is not a file: {self.filepath.absolute()}")

        if not os.access(self.filepath, os.R_OK):
            raise CSVError(f"File is not readable: {self.filepath.absolute()}")

    def _detect_encoding(self) -> str:
        """
        Detect the file encoding by trying common encodings.

        Returns:
            Detected encoding string

        Raises:
            EncodingError: If no supported encoding works
        """
        for encoding in self.COMMON_ENCODINGS:
            try:
                with open(self.filepath, 'r', encoding=encoding) as f:
                    f.read(1024)  # Read a small portion to test encoding
                self._encoding = encoding
                return encoding
            except (UnicodeDecodeError, UnicodeError):
                continue

        raise EncodingError(
            f"Could not determine file encoding. Tried: {', '.join(self.COMMON_ENCODINGS)}"
        )

    def read(self) -> Tuple[List[str], List[Dict[str, str]]]:
        """
        Read the CSV file and return headers and data rows.

        Returns:
            Tuple of (headers, data) where:
            - headers: List of column names
            - data: List of dictionaries mapping column names to values

        Raises:
            EmptyFileError: If the file is empty
            CSVFormatError: If the CSV format is invalid
            EncodingError: If file encoding cannot be determined
        """
        # Detect encoding
        if self._encoding is None:
            self._detect_encoding()

        encoding = self._encoding
        filepath = self.filepath

        try:
            with open(filepath, 'r', encoding=encoding, newline='') as f:
                # Check if file is empty
                first_char = f.read(1)
                if not first_char:
                    raise EmptyFileError(f"File is empty: {filepath.absolute()}")
                f.seek(0)  # Reset to beginning

                # Read CSV - use regular reader first to handle duplicate headers
                csv_reader = csv.reader(f)

                # Read header row
                try:
                    raw_headers = next(csv_reader)
                except StopIteration:
                    raise EmptyFileError(f"File is empty: {filepath.absolute()}")

                # Handle duplicate headers by adding suffixes
                self.headers = []
                header_counts = {}
                for header in raw_headers:
                    # Validate header is non-empty
                    if not header or not header.strip():
                        raise CSVFormatError("CSV file contains empty header names")

                    # Handle duplicates
                    if header in header_counts:
                        header_counts[header] += 1
                        unique_header = f"{header}_{header_counts[header]}"
                    else:
                        header_counts[header] = 0
                        unique_header = header
                    self.headers.append(unique_header)

                # Read data rows
                self.data = []
                for row in csv_reader:
                    if len(row) != len(self.headers):
                        raise CSVFormatError(
                            f"Row {len(self.data) + 2} has {len(row)} columns, expected {len(self.headers)}"
                        )
                    # Create dictionary with (potentially renamed) headers
                    row_dict = dict(zip(self.headers, row))
                    self.data.append(row_dict)

                return self.headers, self.data

        except UnicodeDecodeError as e:
            raise EncodingError(f"Encoding error in file {filepath}: {str(e)}")
        except csv.Error as e:
            raise CSVFormatError(f"CSV parsing error in {filepath}: {str(e)}")

    def get_row_count(self) -> int:
        """
        Get the number of data rows (excluding header).

        Returns:
            Number of data rows

        Raises:
            CSVError: If data hasn't been read yet
        """
        if not self.data:
            raise CSVError("No data loaded. Call read() first.")
        return len(self.data)

    def get_column_count(self) -> int:
        """
        Get the number of columns.

        Returns:
            Number of columns

        Raises:
            CSVError: If data hasn't been read yet
        """
        if not self.headers:
            raise CSVError("No headers loaded. Call read() first.")
        return len(self.headers)

    def get_headers(self) -> List[str]:
        """
        Get the column headers.

        Returns:
            List of column names

        Raises:
            CSVError: If data hasn't been read yet
        """
        if not self.headers:
            raise CSVError("No headers loaded. Call read() first.")
        return self.headers.copy()

    def get_data(self) -> List[Dict[str, str]]:
        """
        Get the loaded data.

        Returns:
            List of dictionaries mapping column names to values

        Raises:
            CSVError: If data hasn't been read yet
        """
        if not self.data:
            raise CSVError("No data loaded. Call read() first.")
        # Return a deep copy to prevent external modifications
        return [row.copy() for row in self.data]


def read_csv_file(filepath: str) -> Tuple[List[str], List[Dict[str, str]]]:
    """
    Convenience function to read a CSV file.

    Args:
        filepath: Path to the CSV file

    Returns:
        Tuple of (headers, data)

    Raises:
        FileNotFoundError: If file doesn't exist
        EmptyFileError: If file is empty
        CSVFormatError: If CSV format is invalid
        EncodingError: If encoding cannot be determined
    """
    reader = CSVReader(filepath)
    return reader.read()