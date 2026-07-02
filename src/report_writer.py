"""
Report Writer Module

Provides functionality for generating Markdown analysis reports from CSV data analysis results.
"""

import os
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


class ReportWriter:
    """
    Generates Markdown analysis reports from data analysis results.

    The report includes:
    - Data Overview
    - Data Statistics (missing values, duplicates, numeric stats, categorical stats)
    - Generated Charts
    - Analysis Conclusions
    """

    def __init__(self, output_path: str, language: str = "zh"):
        """
        Initialize the ReportWriter.

        Args:
            output_path: Path where the Markdown report will be saved
            language: Report language ('zh' for Chinese, 'en' for English)
        """
        self.output_path = Path(output_path)
        self.language = language
        self._ensure_output_dir()

        # Language-specific templates
        self._set_language_templates()

    def _ensure_output_dir(self) -> None:
        """Create output directory if it doesn't exist."""
        output_dir = self.output_path.parent
        output_dir.mkdir(parents=True, exist_ok=True)

    def _set_language_templates(self) -> None:
        """Set language-specific text templates."""
        if self.language == "zh":
            self.titles = {
                'main': 'CSV 数据分析报告',
                'overview': '数据总览',
                'statistics': '数据统计情况',
                'charts': '生成图表',
                'conclusions': '分析结论'
            }
            self.labels = {
                'generated_at': '生成时间',
                'row_count': '数据行数',
                'column_count': '列数',
                'column_names': '列名',
                'column_types': '列类型',
                'numeric': '数值型',
                'categorical': '类别型',
                'missing_values': '缺失值统计',
                'column': '列名',
                'missing_count': '缺失数量',
                'missing_rate': '缺失率',
                'duplicate_rows': '重复行统计',
                'duplicate_count': '重复行数量',
                'duplicate_rate': '重复率',
                'no_duplicates': '无重复行',
                'numeric_stats': '数值列统计',
                'mean': '均值',
                'max': '最大值',
                'min': '最小值',
                'median': '中位数',
                'std': '标准差',
                'count': '有效值数量',
                'missing': '缺失值',
                'no_numeric': '无非数值列',
                'categorical_stats': '类别列统计',
                'unique_count': '唯一值数量',
                'total_count': '总频次',
                'top_categories': 'Top 类别',
                'no_categorical': '无非类别列',
                'chart_path': '图表路径',
                'no_charts': '未生成图表',
                'overall_quality': '数据整体质量',
                'high_quality': '数据质量良好，缺失值和重复行较少',
                'low_quality': '数据存在较多问题（缺失值或重复行较多）',
                'numeric_summary': '数值特征',
                'high_variance': '某些列波动较大（标准差较高）',
                'low_variance': '数值分布较为集中',
                'outliers': '极值情况',
                'has_outliers': '某些列存在明显极值',
                'no_outliers': '数值分布较为均匀',
                'categorical_summary': '类别特征',
                'high_diversity': '类别分布较为均匀',
                'low_diversity': '类别分布不均，存在主导类别',
                'recommendations': '建议',
                'handle_missing': '建议处理缺失值',
                'handle_duplicates': '建议检查并处理重复行',
                'check_outliers': '建议检查极值',
                'no_issues': '数据可用于进一步分析'
            }
        else:  # English
            self.titles = {
                'main': 'CSV Data Analysis Report',
                'overview': 'Data Overview',
                'statistics': 'Data Statistics',
                'charts': 'Generated Charts',
                'conclusions': 'Analysis Conclusions'
            }
            self.labels = {
                'generated_at': 'Generated at',
                'row_count': 'Row Count',
                'column_count': 'Column Count',
                'column_names': 'Column Names',
                'column_types': 'Column Types',
                'numeric': 'Numeric',
                'categorical': 'Categorical',
                'missing_values': 'Missing Values Statistics',
                'column': 'Column',
                'missing_count': 'Missing Count',
                'missing_rate': 'Missing Rate',
                'duplicate_rows': 'Duplicate Rows Statistics',
                'duplicate_count': 'Duplicate Count',
                'duplicate_rate': 'Duplicate Rate',
                'no_duplicates': 'No duplicate rows',
                'numeric_stats': 'Numeric Column Statistics',
                'mean': 'Mean',
                'max': 'Max',
                'min': 'Min',
                'median': 'Median',
                'std': 'Std Dev',
                'count': 'Valid Count',
                'missing': 'Missing',
                'no_numeric': 'No numeric columns',
                'categorical_stats': 'Categorical Column Statistics',
                'unique_count': 'Unique Values',
                'total_count': 'Total Frequency',
                'top_categories': 'Top Categories',
                'no_categorical': 'No categorical columns',
                'chart_path': 'Chart Path',
                'no_charts': 'No charts generated',
                'overall_quality': 'Overall Data Quality',
                'high_quality': 'Good data quality with few missing values and duplicates',
                'low_quality': 'Data has issues (many missing values or duplicates)',
                'numeric_summary': 'Numeric Characteristics',
                'high_variance': 'Some columns have high variance',
                'low_variance': 'Numeric values are relatively concentrated',
                'outliers': 'Outlier Detection',
                'has_outliers': 'Some columns have significant outliers',
                'no_outliers': 'Numeric distribution is relatively uniform',
                'categorical_summary': 'Categorical Characteristics',
                'high_diversity': 'Category distribution is relatively even',
                'low_diversity': 'Category distribution is uneven, with dominant categories',
                'recommendations': 'Recommendations',
                'handle_missing': 'Consider handling missing values',
                'handle_duplicates': 'Consider checking and handling duplicate rows',
                'check_outliers': 'Consider checking outliers',
                'no_issues': 'Data is ready for further analysis'
            }

    def generate_report(
        self,
        data_overview: Dict[str, Any],
        missing_values: Dict[str, int],
        duplicate_info: Dict[str, Any],
        numeric_stats: Dict[str, Dict[str, Any]],
        categorical_stats: Dict[str, Dict[str, Any]],
        chart_paths: List[str] = None
    ) -> str:
        """
        Generate a comprehensive Markdown analysis report.

        Args:
            data_overview: Data overview information
            missing_values: Missing values count per column
            duplicate_info: Duplicate rows information
            numeric_stats: Statistics for numeric columns
            categorical_stats: Statistics for categorical columns
            chart_paths: List of relative paths to generated charts

        Returns:
            Path to the generated report file
        """
        if chart_paths is None:
            chart_paths = []

        # Build report sections
        sections = [
            self._generate_header(),
            self._generate_data_overview_section(data_overview),
            self._generate_statistics_section(
                missing_values,
                duplicate_info,
                numeric_stats,
                categorical_stats
            ),
            self._generate_charts_section(chart_paths),
            self._generate_conclusions_section(
                data_overview,
                missing_values,
                duplicate_info,
                numeric_stats,
                categorical_stats
            )
        ]

        # Combine all sections
        report_content = '\n\n'.join(sections)

        # Write report to file
        with open(self.output_path, 'w', encoding='utf-8') as f:
            f.write(report_content)

        return str(self.output_path.absolute())

    def _generate_header(self) -> str:
        """Generate report header."""
        generated_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        header = f"""# {self.titles['main']}

**{self.labels['generated_at']}:** {generated_time}

---

"""
        return header

    def _generate_data_overview_section(self, data_overview: Dict[str, Any]) -> str:
        """Generate data overview section."""
        row_count = data_overview.get('row_count', 0)
        column_count = data_overview.get('column_count', 0)
        column_names = data_overview.get('column_names', [])
        column_types = data_overview.get('column_types', {})

        # Build column type summary
        column_type_lines = []
        for col, col_type in column_types.items():
            type_label = self.labels['numeric'] if col_type == 'numeric' else self.labels['categorical']
            column_type_lines.append(f"- `{col}`: {type_label}")

        section = f"""## {self.titles['overview']}

| {self.labels['row_count']} | {self.labels['column_count']} |
|:---:|:---:|
| {row_count} | {column_count} |

**{self.labels['column_names']}:**
{', '.join([f'`{name}`' for name in column_names])}

**{self.labels['column_types']}:**
{chr(10).join(column_type_lines)}

"""
        return section

    def _generate_statistics_section(
        self,
        missing_values: Dict[str, int],
        duplicate_info: Dict[str, Any],
        numeric_stats: Dict[str, Dict[str, Any]],
        categorical_stats: Dict[str, Dict[str, Any]]
    ) -> str:
        """Generate data statistics section."""
        total_rows = duplicate_info.get('total_rows', 0)

        # Missing values table
        missing_section = self._generate_missing_values_section(missing_values, total_rows)

        # Duplicate rows section
        duplicate_section = self._generate_duplicate_section(duplicate_info)

        # Numeric statistics section
        numeric_section = self._generate_numeric_stats_section(numeric_stats)

        # Categorical statistics section
        categorical_section = self._generate_categorical_stats_section(categorical_stats)

        section = f"""## {self.titles['statistics']}

### {self.labels['missing_values']}

{missing_section}

### {self.labels['duplicate_rows']}

{duplicate_section}

### {self.labels['numeric_stats']}

{numeric_section}

### {self.labels['categorical_stats']}

{categorical_section}

"""
        return section

    def _generate_missing_values_section(
        self,
        missing_values: Dict[str, int],
        total_rows: int
    ) -> str:
        """Generate missing values statistics table."""
        if not missing_values:
            return self.labels['no_missing'] if self.language == 'zh' else 'No missing values'

        # Build table rows
        rows = []
        for col, count in missing_values.items():
            rate = (count / total_rows * 100) if total_rows > 0 else 0
            rows.append(f"| `{col}` | {count} | {rate:.2f}% |")

        # Build table header
        header = f"| {self.labels['column']} | {self.labels['missing_count']} | {self.labels['missing_rate']} |"
        separator = "|:---:|:---:|:---:|"

        # Combine table
        table = '\n'.join([header, separator] + rows)

        # Calculate total missing
        total_missing = sum(missing_values.values())
        summary = f"\n**Total Missing Values:** {total_missing}"

        return table + summary

    def _generate_duplicate_section(self, duplicate_info: Dict[str, Any]) -> str:
        """Generate duplicate rows statistics."""
        duplicate_count = duplicate_info.get('duplicate_count', 0)
        duplicate_rate = duplicate_info.get('duplicate_percentage', 0)
        total_rows = duplicate_info.get('total_rows', 0)

        if duplicate_count == 0:
            return f"✅ {self.labels['no_duplicates']}"

        return f"""| {self.labels['duplicate_count']} | {self.labels['duplicate_rate']} |
|:---:|:---:|
| {duplicate_count} | {duplicate_rate:.2f}% |

**Total Rows:** {total_rows}"""

    def _generate_numeric_stats_section(self, numeric_stats: Dict[str, Dict[str, Any]]) -> str:
        """Generate numeric column statistics table."""
        if not numeric_stats:
            return self.labels['no_numeric']

        # Build table header
        header = f"| {self.labels['column']} | {self.labels['mean']} | {self.labels['max']} | {self.labels['min']} | {self.labels['median']} | {self.labels['std']} | {self.labels['count']} | {self.labels['missing']} |"
        separator = "|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|"

        # Build table rows
        rows = []
        for col, stats in numeric_stats.items():
            mean_val = f"{stats['mean']:.2f}" if stats['mean'] is not None else 'N/A'
            max_val = f"{stats['max']:.2f}" if stats['max'] is not None else 'N/A'
            min_val = f"{stats['min']:.2f}" if stats['min'] is not None else 'N/A'
            median_val = f"{stats['median']:.2f}" if stats['median'] is not None else 'N/A'
            std_val = f"{stats['std']:.2f}" if stats['std'] is not None else 'N/A'

            row = f"| `{col}` | {mean_val} | {max_val} | {min_val} | {median_val} | {std_val} | {stats['count']} | {stats['missing']} |"
            rows.append(row)

        # Combine table
        return '\n'.join([header, separator] + rows)

    def _generate_categorical_stats_section(self, categorical_stats: Dict[str, Dict[str, Any]]) -> str:
        """Generate categorical column statistics."""
        if not categorical_stats:
            return self.labels['no_categorical']

        # Build subsections for each categorical column
        subsections = []
        for col, stats in categorical_stats.items():
            top_cats = stats.get('top_categories', [])
            top_n = len(top_cats)

            if top_n == 0:
                continue

            # Build table for top categories
            cat_rows = []
            for cat, count in top_cats:
                cat_rows.append(f"| {cat} | {count} |")

            cat_header = f"| {self.labels['category'] if 'category' in self.labels else 'Category'} | {self.labels['count']} |"
            cat_separator = "|:---|:---:|"

            cat_table = '\n'.join([cat_header, cat_separator] + cat_rows)

            subsection = f"""#### `{col}`

| {self.labels['unique_count']} | {self.labels['total_count']} |
|:---:|:---:|
| {stats['unique_count']} | {stats['total_count']} |

**{self.labels['top_categories']} (Top {top_n}):**

{cat_table}"""

            subsections.append(subsection)

        return '\n\n'.join(subsections)

    def _generate_charts_section(self, chart_paths: List[str]) -> str:
        """Generate charts section."""
        if not chart_paths:
            return f"### {self.titles['charts']}\n\n{self.labels['no_charts']}"

        chart_links = []
        for path in chart_paths:
            filename = os.path.basename(path)
            chart_links.append(f"- [{filename}]({path})")

        section = f"""### {self.titles['charts']}

{chr(10).join(chart_links)}

"""
        return section

    def _generate_conclusions_section(
        self,
        data_overview: Dict[str, Any],
        missing_values: Dict[str, int],
        duplicate_info: Dict[str, Any],
        numeric_stats: Dict[str, Dict[str, Any]],
        categorical_stats: Dict[str, Dict[str, Any]]
    ) -> str:
        """Generate analysis conclusions section."""
        conclusions = []
        recommendations = []

        # Data quality assessment
        total_rows = data_overview.get('row_count', 0)
        total_missing = sum(missing_values.values())
        duplicate_count = duplicate_info.get('duplicate_count', 0)
        duplicate_rate = duplicate_info.get('duplicate_percentage', 0)

        missing_rate = (total_missing / (total_rows * len(missing_values))) * 100 if total_rows > 0 and missing_values else 0

        if missing_rate < 5 and duplicate_rate < 5:
            conclusions.append(f"- ✅ {self.labels['high_quality']}")
        else:
            conclusions.append(f"- ⚠️ {self.labels['low_quality']}")

        # Numeric analysis
        if numeric_stats:
            has_high_variance = any(stats.get('std', 0) > 0 and stats.get('mean', 0) > 0 and (stats['std'] / stats['mean'] > 0.5) for stats in numeric_stats.values())
            has_outliers = self._detect_outliers(numeric_stats)

            if has_high_variance:
                conclusions.append(f"- {self.labels['high_variance']}")
            else:
                conclusions.append(f"- {self.labels['low_variance']}")

            if has_outliers:
                conclusions.append(f"- {self.labels['has_outliers']}")
                recommendations.append(f"- {self.labels['check_outliers']}")
            else:
                conclusions.append(f"- {self.labels['no_outliers']}")

        # Categorical analysis
        if categorical_stats:
            has_low_diversity = any(
                stats.get('total_count', 0) > 0 and
                len(stats.get('top_categories', [])) > 0 and
                (stats['top_categories'][0][1] / stats['total_count'] > 0.5)
                for stats in categorical_stats.values()
            )

            if has_low_diversity:
                conclusions.append(f"- {self.labels['low_diversity']}")
            else:
                conclusions.append(f"- {self.labels['high_diversity']}")

        # Recommendations
        if missing_rate > 10:
            recommendations.append(f"- {self.labels['handle_missing']}")
        if duplicate_rate > 5:
            recommendations.append(f"- {self.labels['handle_duplicates']}")
        if not recommendations:
            recommendations.append(f"- {self.labels['no_issues']}")

        # Build section
        conclusions_text = '\n'.join(conclusions)
        recommendations_text = '\n'.join(recommendations)

        section = f"""## {self.titles['conclusions']}

### {self.labels['overall_quality']}

{conclusions_text}

### {self.labels['recommendations']}

{recommendations_text}

---

*Report generated by CSV Report Generator*

"""
        return section

    @staticmethod
    def _detect_outliers(numeric_stats: Dict[str, Dict[str, Any]]) -> bool:
        """
        Detect if any numeric column has significant outliers.

        Args:
            numeric_stats: Statistics for numeric columns

        Returns:
            True if outliers are detected, False otherwise
        """
        for stats in numeric_stats.values():
            mean = stats.get('mean', 0)
            std = stats.get('std', 0)
            max_val = stats.get('max', 0)
            min_val = stats.get('min', 0)

            if mean is None or std is None or std == 0:
                continue

            # Check if max or min is beyond 3 standard deviations
            if max_val and mean and (max_val - mean) > 3 * std:
                return True
            if min_val and mean and (mean - min_val) > 3 * std:
                return True

        return False


def generate_markdown_report(
    output_path: str,
    data_overview: Dict[str, Any],
    missing_values: Dict[str, int],
    duplicate_info: Dict[str, Any],
    numeric_stats: Dict[str, Dict[str, Any]],
    categorical_stats: Dict[str, Dict[str, Any]],
    chart_paths: List[str] = None,
    language: str = "zh"
) -> str:
    """
    Convenience function to generate a Markdown report.

    Args:
        output_path: Path where the report will be saved
        data_overview: Data overview information
        missing_values: Missing values count per column
        duplicate_info: Duplicate rows information
        numeric_stats: Statistics for numeric columns
        categorical_stats: Statistics for categorical columns
        chart_paths: List of relative paths to generated charts
        language: Report language ('zh' or 'en')

    Returns:
        Path to the generated report file
    """
    writer = ReportWriter(output_path, language)
    return writer.generate_report(
        data_overview=data_overview,
        missing_values=missing_values,
        duplicate_info=duplicate_info,
        numeric_stats=numeric_stats,
        categorical_stats=categorical_stats,
        chart_paths=chart_paths
    )