"""Water Quality Statistical Analysis Module"""
import pandas as pd
import numpy as np
from typing import Dict, Tuple


def compute_statistics(timeseries: pd.DataFrame, metric_column: str) -> Dict:
    """
    Compute statistical measures for a water quality metric.

    Args:
        timeseries: DataFrame with 'date' and metric column
        metric_column: Column name to analyze

    Returns:
        Dict with: mean, median, min, max, std_dev, count
    """
    if timeseries.empty or metric_column not in timeseries.columns:
        return {
            'mean': None,
            'median': None,
            'min': None,
            'max': None,
            'std_dev': None,
            'count': 0
        }

    values = timeseries[metric_column].dropna()

    return {
        'mean': values.mean(),
        'median': values.median(),
        'min': values.min(),
        'max': values.max(),
        'std_dev': values.std(),
        'count': len(values)
    }


def detect_anomalies(timeseries: pd.DataFrame, metric_column: str, threshold=2.0) -> pd.DataFrame:
    """
    Detect anomalies using standard deviation threshold.

    Args:
        timeseries: DataFrame with 'date' and metric column
        metric_column: Column name to analyze
        threshold: Number of std devs for anomaly detection (default: 2)

    Returns:
        DataFrame with anomaly indicators
    """
    if timeseries.empty or metric_column not in timeseries.columns:
        return timeseries.copy()

    df = timeseries.copy()
    values = df[metric_column].dropna()

    mean = values.mean()
    std = values.std()

    # Mark anomalies
    df['is_anomaly'] = (
        (df[metric_column] > mean + threshold * std) |
        (df[metric_column] < mean - threshold * std)
    )

    return df


def categorize_status(value: float, metric_type: str) -> Tuple[str, str]:
    """
    Categorize water quality status based on index value and type.

    Args:
        value: Index value (0-100 scale)
        metric_type: 'turbidity' or 'chlorophyll'

    Returns:
        Tuple of (status_label, color)
    """
    if value is None:
        return "Unknown", "gray"

    if metric_type.lower() == 'turbidity':
        # Lower turbidity is better
        if value < 25:
            return "Good", "green"
        elif value < 50:
            return "Moderate", "orange"
        else:
            return "Poor", "red"

    elif metric_type.lower() == 'chlorophyll':
        # Higher chlorophyll indicates algae bloom
        if value < 30:
            return "Good", "green"
        elif value < 60:
            return "Moderate", "orange"
        else:
            return "Poor", "red"

    return "Unknown", "gray"


def compute_monthly_averages(timeseries: pd.DataFrame, metric_column: str) -> pd.DataFrame:
    """
    Compute monthly average values for seasonal trend analysis.

    Args:
        timeseries: DataFrame with 'date' and metric column
        metric_column: Column name to analyze

    Returns:
        DataFrame with monthly averages
    """
    if timeseries.empty or metric_column not in timeseries.columns:
        return pd.DataFrame()

    df = timeseries.copy()
    df['month'] = pd.to_datetime(df['date']).dt.to_period('M')

    monthly = df.groupby('month')[metric_column].agg(['mean', 'min', 'max', 'count']).reset_index()
    monthly.columns = ['month', 'mean', 'min', 'max', 'count']
    monthly['month_str'] = monthly['month'].astype(str)

    return monthly


def get_current_value(timeseries: pd.DataFrame, metric_column: str, latest=True):
    """
    Get the current (or latest) value from timeseries.

    Args:
        timeseries: DataFrame with 'date' and metric column
        metric_column: Column name
        latest: If True, return latest observation; else most recent

    Returns:
        Tuple of (value, date_str)
    """
    if timeseries.empty or metric_column not in timeseries.columns:
        return None, "N/A"

    # Get latest non-null value
    valid_data = timeseries.dropna(subset=[metric_column])
    if valid_data.empty:
        return None, "N/A"

    row = valid_data.iloc[-1]
    return row[metric_column], row['date']


def count_anomalies(timeseries: pd.DataFrame, metric_column: str, threshold=2.0) -> int:
    """
    Count the number of anomalies in the time series.

    Args:
        timeseries: DataFrame with 'date' and metric column
        metric_column: Column name
        threshold: Number of std devs

    Returns:
        Count of anomalies
    """
    if timeseries.empty or metric_column not in timeseries.columns:
        return 0

    values = timeseries[metric_column].dropna()
    mean = values.mean()
    std = values.std()

    anomalies = (
        (values > mean + threshold * std) |
        (values < mean - threshold * std)
    ).sum()

    return int(anomalies)


def get_status_summary(df_ndti: pd.DataFrame, df_ndci: pd.DataFrame) -> Dict:
    """
    Generate a comprehensive status summary for both metrics.

    Args:
        df_ndti: NDTI timeseries DataFrame
        df_ndci: NDCI timeseries DataFrame

    Returns:
        Dictionary with status information
    """
    ndti_val, ndti_date = get_current_value(df_ndti, 'ndti')
    ndci_val, ndci_date = get_current_value(df_ndci, 'ndci')

    ndti_stats = compute_statistics(df_ndti, 'ndti')
    ndci_stats = compute_statistics(df_ndci, 'ndci')

    ndti_status, ndti_color = categorize_status(ndti_val, 'turbidity')
    ndci_status, ndci_color = categorize_status(ndci_val, 'chlorophyll')

    ndti_anomalies = count_anomalies(df_ndti, 'ndti')
    ndci_anomalies = count_anomalies(df_ndci, 'ndci')

    return {
        'turbidity': {
            'current_value': ndti_val,
            'current_date': ndti_date,
            'status': ndti_status,
            'color': ndti_color,
            'mean': ndti_stats['mean'],
            'median': ndti_stats['median'],
            'max': ndti_stats['max'],
            'min': ndti_stats['min'],
            'anomaly_count': ndti_anomalies,
            'sample_count': ndti_stats['count']
        },
        'chlorophyll': {
            'current_value': ndci_val,
            'current_date': ndci_date,
            'status': ndci_status,
            'color': ndci_color,
            'mean': ndci_stats['mean'],
            'median': ndci_stats['median'],
            'max': ndci_stats['max'],
            'min': ndci_stats['min'],
            'anomaly_count': ndci_anomalies,
            'sample_count': ndci_stats['count']
        }
    }
