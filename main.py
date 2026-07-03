"""
CSV Report Generator - Main Entry Point

Command-line tool for CSV data analysis and automated Markdown report generation.

Usage:
    python main.py --input data/sample.csv --output outputs/report.md
"""

import argparse
import sys
from pathlib import Path

# Import project modules
from src.csv_reader import CSVReader, FileNotFoundError, EmptyFileError, CSVFormatError, EncodingError
from src.data_analyzer import DataAnalyzer
from src.chart_generator import ChartGenerator, ChartGenerationError, is_matplotlib_available
from src.report_writer import ReportWriter


def parse_arguments() -> argparse.Namespace:
    """
    Parse command-line arguments.

    Returns:
        Parsed arguments namespace
    """
    parser = argparse.ArgumentParser(
        description='CSV Report Generator - Analyze CSV data and generate Markdown reports',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --input data/sample.csv --output outputs/report.md
  python main.py -i data.csv -o report.md --lang en --charts-dir my_charts
  python main.py --input data/sample.csv --output outputs/report.md --no-charts
        """
    )

    parser.add_argument(
        '-i', '--input',
        required=True,
        type=str,
        help='Path to the input CSV file'
    )

    parser.add_argument(
        '-o', '--output',
        required=True,
        type=str,
        help='Path to the output Markdown report file'
    )

    parser.add_argument(
        '--lang',
        type=str,
        choices=['zh', 'en'],
        default='zh',
        help='Report language: zh (Chinese) or en (English). Default: zh'
    )

    parser.add_argument(
        '--charts-dir',
        type=str,
        default='charts',
        help='Directory where charts will be saved. Default: charts'
    )

    parser.add_argument(
        '--no-charts',
        action='store_true',
        help='Skip chart generation'
    )

    parser.add_argument(
        '--top-n',
        type=int,
        default=10,
        help='Number of top categories to display. Default: 10'
    )

    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Enable verbose output'
    )

    return parser.parse_args()


def print_verbose(message: str, verbose: bool) -> None:
    """
    Print message if verbose mode is enabled.

    Args:
        message: Message to print
        verbose: Whether verbose mode is enabled
    """
    if verbose:
        print(f"[INFO] {message}")


def main() -> int:
    """
    Main entry point for the CSV Report Generator.

    Returns:
        Exit code (0 for success, non-zero for failure)
    """
    # Parse command-line arguments
    args = parse_arguments()

    # Get output directory for relative path calculation
    output_path = Path(args.output)
    charts_dir = Path(args.charts_dir)

    try:
        # Step 1: Read CSV file
        print_verbose(f"Reading CSV file: {args.input}", args.verbose)
        reader = CSVReader(args.input)
        headers, data = reader.read()
        print_verbose(f"Successfully read {len(data)} rows with {len(headers)} columns", args.verbose)

        # Step 2: Analyze data
        print_verbose("Analyzing data...", args.verbose)
        analyzer = DataAnalyzer(headers, data)

        # Get data overview
        data_overview = analyzer.get_data_overview()
        print_verbose(f"Data overview: {data_overview['row_count']} rows, {data_overview['column_count']} columns", args.verbose)

        # Get missing values
        missing_values = data_overview.get('missing_values', {})

        # Get duplicate information
        duplicate_info = {
            'duplicate_count': data_overview.get('duplicate_row_count', 0),
            'duplicate_percentage': data_overview.get('duplicate_percentage', 0),
            'total_rows': data_overview.get('row_count', 0)
        }

        # Get numeric statistics
        numeric_stats = analyzer.get_all_numeric_stats()
        print_verbose(f"Found {len(numeric_stats)} numeric columns", args.verbose)

        # Get categorical statistics
        categorical_stats = analyzer.get_all_categorical_stats(top_n=args.top_n)
        print_verbose(f"Found {len(categorical_stats)} categorical columns", args.verbose)

        # Step 3: Generate charts
        chart_paths = []
        if not args.no_charts:
            print_verbose("Generating charts...", args.verbose)

            if not is_matplotlib_available():
                print("[WARNING] matplotlib is not installed. Skipping chart generation.")
                print("[INFO] Install matplotlib with: pip install matplotlib")
            else:
                try:
                    chart_generator = ChartGenerator(output_dir=str(charts_dir))

                    # Generate missing values chart
                    if missing_values and any(count > 0 for count in missing_values.values()):
                        print_verbose("Generating missing values chart...", args.verbose)
                        chart_path = chart_generator.generate_missing_values_chart(
                            missing_values=missing_values,
                            title="Missing Values by Column"
                        )
                        # Convert to relative path from output directory
                        chart_rel_path = str(Path(chart_path).relative_to(output_path.parent))
                        chart_paths.append(chart_rel_path)
                        print_verbose(f"Chart saved: {chart_path}", args.verbose)
                    else:
                        print_verbose("No missing values to chart", args.verbose)

                    # Optionally generate one numeric histogram (first numeric column)
                    if numeric_stats:
                        first_numeric_col = list(numeric_stats.keys())[0]
                        print_verbose(f"Generating histogram for {first_numeric_col}...", args.verbose)

                        # Extract values from data
                        values = []
                        for row in data:
                            value = row.get(first_numeric_col, '').strip()
                            if value and value.lower() not in ['', 'null', 'none', 'na', 'n/a', '-']:
                                try:
                                    values.append(float(value))
                                except ValueError:
                                    continue

                        if values:
                            chart_path = chart_generator.generate_numeric_histogram(
                                column_name=first_numeric_col,
                                values=values,
                                title=f"Distribution of {first_numeric_col}"
                            )
                            chart_rel_path = str(Path(chart_path).relative_to(output_path.parent))
                            chart_paths.append(chart_rel_path)
                            print_verbose(f"Chart saved: {chart_path}", args.verbose)

                    # Optionally generate one categorical bar chart (first categorical column)
                    if categorical_stats:
                        first_cat_col = list(categorical_stats.keys())[0]
                        cat_stats = categorical_stats[first_cat_col]
                        top_categories = cat_stats.get('top_categories', [])

                        if top_categories:
                            categories = [cat for cat, _ in top_categories]
                            counts = [count for _, count in top_categories]

                            print_verbose(f"Generating bar chart for {first_cat_col}...", args.verbose)
                            chart_path = chart_generator.generate_categorical_bar_chart(
                                column_name=first_cat_col,
                                categories=categories,
                                counts=counts,
                                title=f"Frequency Distribution of {first_cat_col}",
                                top_n=min(len(categories), args.top_n)
                            )
                            chart_rel_path = str(Path(chart_path).relative_to(output_path.parent))
                            chart_paths.append(chart_rel_path)
                            print_verbose(f"Chart saved: {chart_path}", args.verbose)

                except ChartGenerationError as e:
                    print(f"[WARNING] Chart generation failed: {str(e)}")
                    print("[INFO] Continuing with report generation...")
        else:
            print_verbose("Chart generation skipped (--no-charts flag)", args.verbose)

        # Step 4: Generate Markdown report
        print_verbose("Generating Markdown report...", args.verbose)
        report_writer = ReportWriter(output_path=args.output, language=args.lang)
        report_path = report_writer.generate_report(
            data_overview=data_overview,
            missing_values=missing_values,
            duplicate_info=duplicate_info,
            numeric_stats=numeric_stats,
            categorical_stats=categorical_stats,
            chart_paths=chart_paths
        )

        # Success
        print(f"\n[SUCCESS] Report generated successfully!")
        print(f"[INFO] Report saved to: {report_path}")

        if chart_paths:
            print(f"[INFO] Charts generated: {len(chart_paths)}")
            for chart_path in chart_paths:
                print(f"       - {chart_path}")

        print(f"[INFO] Summary:")
        print(f"       - Rows: {data_overview['row_count']}")
        print(f"       - Columns: {data_overview['column_count']}")
        print(f"       - Numeric columns: {len(numeric_stats)}")
        print(f"       - Categorical columns: {len(categorical_stats)}")
        print(f"       - Missing values: {sum(missing_values.values())}")
        print(f"       - Duplicate rows: {duplicate_info['duplicate_count']}")

        return 0

    except FileNotFoundError as e:
        print(f"[ERROR] File not found: {str(e)}")
        print(f"[INFO] Please check the file path: {args.input}")
        return 1

    except EmptyFileError as e:
        print(f"[ERROR] {str(e)}")
        print(f"[INFO] The file appears to be empty: {args.input}")
        return 1

    except CSVFormatError as e:
        print(f"[ERROR] CSV format error: {str(e)}")
        print(f"[INFO] Please check that the file is a valid CSV: {args.input}")
        return 1

    except EncodingError as e:
        print(f"[ERROR] Encoding error: {str(e)}")
        print(f"[INFO] Could not read the file encoding. Please ensure the file is UTF-8 encoded: {args.input}")
        return 1

    except KeyboardInterrupt:
        print("\n[INFO] Operation cancelled by user")
        return 130

    except Exception as e:
        print(f"[ERROR] Unexpected error: {str(e)}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())