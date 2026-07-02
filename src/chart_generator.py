"""
Chart Generator Module

Provides functionality for generating statistical charts from CSV data analysis results.
"""

import os
from pathlib import Path
from typing import Dict, List, Optional, Tuple

try:
    import matplotlib.pyplot as plt
    import matplotlib
    matplotlib.use('Agg')  # Use non-interactive backend
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False


class ChartGenerationError(Exception):
    """Raised when chart generation fails."""
    pass


class ChartGenerator:
    """
    Generates statistical charts from data analysis results.

    Currently supports:
    - Missing values bar chart
    """

    def __init__(self, output_dir: str = "charts"):
        """
        Initialize the ChartGenerator.

        Args:
            output_dir: Directory where charts will be saved
        """
        self.output_dir = Path(output_dir)
        self._ensure_output_dir()

    def _ensure_output_dir(self) -> None:
        """Create output directory if it doesn't exist."""
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def _check_matplotlib(self) -> None:
        """Check if matplotlib is available."""
        if not MATPLOTLIB_AVAILABLE:
            raise ChartGenerationError(
                "matplotlib is required for chart generation. "
                "Install it with: pip install matplotlib"
            )

    def generate_missing_values_chart(
        self,
        missing_values: Dict[str, int],
        title: str = "Missing Values by Column",
        figsize: Tuple[int, int] = (12, 6),
        color: str = '#ff6b6b',
        rotation: int = 45
    ) -> str:
        """
        Generate a bar chart showing missing values for each column.

        Args:
            missing_values: Dictionary mapping column names to missing value counts
            title: Chart title
            figsize: Figure size (width, height) in inches
            color: Bar color
            rotation: Label rotation angle in degrees

        Returns:
            Path to the saved chart file

        Raises:
            ChartGenerationError: If matplotlib is not available or chart generation fails
        """
        self._check_matplotlib()

        if not missing_values:
            raise ChartGenerationError("No missing values data provided")

        # Prepare data
        columns = list(missing_values.keys())
        counts = list(missing_values.values())

        # Create figure
        fig, ax = plt.subplots(figsize=figsize)

        # Create bar chart
        bars = ax.bar(columns, counts, color=color, alpha=0.8)

        # Customize chart
        ax.set_xlabel('Columns', fontsize=12, fontweight='bold')
        ax.set_ylabel('Missing Values Count', fontsize=12, fontweight='bold')
        ax.set_title(title, fontsize=14, fontweight='bold', pad=20)

        # Rotate x-axis labels if needed
        if rotation > 0:
            plt.xticks(rotation=rotation, ha='right')

        # Add value labels on top of bars
        for bar in bars:
            height = bar.get_height()
            if height > 0:
                ax.text(bar.get_x() + bar.get_width() / 2., height,
                       f'{int(height)}',
                       ha='center', va='bottom', fontsize=10)

        # Add grid for better readability
        ax.grid(axis='y', alpha=0.3, linestyle='--')
        ax.set_axisbelow(True)

        # Adjust layout to prevent label cutoff
        plt.tight_layout()

        # Save chart
        filename = "missing_values_chart.png"
        filepath = self.output_dir / filename
        plt.savefig(filepath, dpi=150, bbox_inches='tight')
        plt.close(fig)

        return str(filepath.absolute())

    def generate_numeric_histogram(
        self,
        column_name: str,
        values: List[float],
        title: Optional[str] = None,
        bins: int = 30,
        figsize: Tuple[int, int] = (10, 6),
        color: str = '#4ecdc4'
    ) -> str:
        """
        Generate a histogram for a numeric column's distribution.

        Args:
            column_name: Name of the numeric column
            values: List of numeric values
            title: Chart title (auto-generated if None)
            bins: Number of histogram bins
            figsize: Figure size (width, height) in inches
            color: Histogram color

        Returns:
            Path to the saved chart file

        Raises:
            ChartGenerationError: If matplotlib is not available or chart generation fails
        """
        self._check_matplotlib()

        if not values:
            raise ChartGenerationError("No values provided for histogram")

        # Generate title if not provided
        if title is None:
            title = f"Distribution of {column_name}"

        # Create figure
        fig, ax = plt.subplots(figsize=figsize)

        # Create histogram
        n, bins_edges, patches = ax.hist(values, bins=bins, color=color, alpha=0.7, edgecolor='black')

        # Customize chart
        ax.set_xlabel(column_name, fontsize=12, fontweight='bold')
        ax.set_ylabel('Frequency', fontsize=12, fontweight='bold')
        ax.set_title(title, fontsize=14, fontweight='bold', pad=20)

        # Add statistics text box
        mean_val = sum(values) / len(values)
        min_val = min(values)
        max_val = max(values)

        stats_text = f'Mean: {mean_val:.2f}\nMin: {min_val:.2f}\nMax: {max_val:.2f}'
        ax.text(0.95, 0.95, stats_text, transform=ax.transAxes,
               fontsize=10, verticalalignment='top', horizontalalignment='right',
               bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

        # Add grid for better readability
        ax.grid(axis='y', alpha=0.3, linestyle='--')
        ax.set_axisbelow(True)

        # Adjust layout
        plt.tight_layout()

        # Save chart
        filename = f"histogram_{column_name}.png"
        filepath = self.output_dir / filename
        plt.savefig(filepath, dpi=150, bbox_inches='tight')
        plt.close(fig)

        return str(filepath.absolute())

    def generate_categorical_bar_chart(
        self,
        column_name: str,
        categories: List[str],
        counts: List[int],
        title: Optional[str] = None,
        top_n: int = 10,
        figsize: Tuple[int, int] = (12, 6),
        color: str = '#45b7d1',
        rotation: int = 45
    ) -> str:
        """
        Generate a bar chart for categorical column frequency.

        Args:
            column_name: Name of the categorical column
            categories: List of category names
            counts: List of frequency counts (corresponding to categories)
            title: Chart title (auto-generated if None)
            top_n: Number of top categories to display
            figsize: Figure size (width, height) in inches
            color: Bar color
            rotation: Label rotation angle in degrees

        Returns:
            Path to the saved chart file

        Raises:
            ChartGenerationError: If matplotlib is not available or chart generation fails
        """
        self._check_matplotlib()

        if not categories or not counts or len(categories) != len(counts):
            raise ChartGenerationError("Categories and counts must be non-empty and of equal length")

        # Generate title if not provided
        if title is None:
            title = f"Frequency Distribution of {column_name}"

        # Limit to top N categories
        if len(categories) > top_n:
            categories = categories[:top_n]
            counts = counts[:top_n]

        # Create figure
        fig, ax = plt.subplots(figsize=figsize)

        # Create bar chart
        bars = ax.bar(categories, counts, color=color, alpha=0.8)

        # Customize chart
        ax.set_xlabel(column_name, fontsize=12, fontweight='bold')
        ax.set_ylabel('Frequency', fontsize=12, fontweight='bold')
        ax.set_title(title, fontsize=14, fontweight='bold', pad=20)

        # Rotate x-axis labels if needed
        if rotation > 0:
            plt.xticks(rotation=rotation, ha='right')

        # Add value labels on top of bars
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2., height,
                   f'{int(height)}',
                   ha='center', va='bottom', fontsize=9)

        # Add grid for better readability
        ax.grid(axis='y', alpha=0.3, linestyle='--')
        ax.set_axisbelow(True)

        # Adjust layout
        plt.tight_layout()

        # Save chart
        filename = f"categorical_{column_name}.png"
        filepath = self.output_dir / filename
        plt.savefig(filepath, dpi=150, bbox_inches='tight')
        plt.close(fig)

        return str(filepath.absolute())


def is_matplotlib_available() -> bool:
    """
    Check if matplotlib is installed.

    Returns:
        True if matplotlib is available, False otherwise
    """
    return MATPLOTLIB_AVAILABLE