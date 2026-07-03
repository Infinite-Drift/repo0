# Test Suite for CSV Report Generator

## Test Points

This test suite includes 6 main test points focusing on edge cases and invalid inputs:

### 1. File Not Found Error Handling (`test_file_not_found_error`)
**Module:** `src/csv_reader.py`

Tests that `FileNotFoundError` is raised when the specified CSV file doesn't exist.

**Edge Case:** Non-existent file path

---

### 2. Empty File Error Handling (`test_empty_file_error`)
**Module:** `src/csv_reader.py`

Tests that `EmptyFileError` is raised when attempting to read an empty CSV file.

**Edge Case:** Empty CSV file (0 bytes)

---

### 3. CSV Format Error Handling (`test_csv_format_error`)
**Module:** `src/csv_reader.py`

Tests that `CSVFormatError` is raised for malformed CSV files with inconsistent column counts.

**Edge Case:** CSV with missing or extra columns in some rows

---

### 4. Data Analysis with Missing Values (`test_analyze_data_with_missing_values`)
**Module:** `src/data_analyzer.py`

Tests analysis of CSV data containing null/missing values.

**Edge Case:** Data with missing values (empty cells, null strings)

---

### 5. Data Analysis with Duplicate Rows (`test_analyze_data_with_duplicate_rows`)
**Module:** `src/data_analyzer.py`

Tests detection and reporting of duplicate rows in CSV data.

**Edge Case:** Data with duplicate records

---

### 6. Data Analysis with Mixed Data Types (`test_analyze_mixed_data_types`)
**Module:** `src/data_analyzer.py`

Tests automatic detection and handling of mixed numeric and categorical data types.

**Edge Case:** Automatic type inference for columns with mixed data

---

## Additional Tests

The suite also includes additional tests for:

- **Single row data:** Analysis with only one data row
- **Single column data:** Analysis with only one column
- **All numeric data:** CSV containing only numeric columns
- **All categorical data:** CSV containing only categorical columns
- **Chart generation:** Missing values chart generation (requires matplotlib)
- **Report generation:** Chinese and English report generation

---

## Running Tests

### Install dependencies:

```bash
pip install -r requirements.txt
```

### Run all tests:

```bash
python -m pytest tests
```

### Run with verbose output:

```bash
python -m pytest tests -v
```

### Run specific test module:

```bash
python -m pytest tests/test_modules.py
```

### Run specific test:

```bash
python -m pytest tests/test_modules.py::TestCSVReader::test_file_not_found_error
```

### Run with coverage:

```bash
python -m pytest tests --cov=src --cov-report=html
```

---

## Test Structure

```
tests/
├── __init__.py          # Package initialization
├── conftest.py          # Pytest fixtures and configuration
└── test_modules.py      # Main test suite with 6 test points
```

---

## Fixtures

The `conftest.py` file provides the following fixtures:

- `temp_dir`: Temporary directory for test files
- `sample_csv_file`: Valid CSV file with mixed data
- `empty_csv_file`: Empty CSV file
- `invalid_csv_file`: CSV with format errors
- `csv_with_missing_values`: CSV with missing values
- `csv_with_duplicates`: CSV with duplicate rows
- `csv_numeric_only`: CSV with only numeric columns
- `csv_categorical_only`: CSV with only categorical columns
- `single_row_csv`: CSV with only one data row
- `single_column_csv`: CSV with only one column