"""Data Export Module for CSV and GeoJSON"""
import pandas as pd
import json
from typing import Dict, Any
import io


def export_timeseries_csv(df_ndti: pd.DataFrame, df_ndci: pd.DataFrame) -> bytes:
    """
    Export combined time series data to CSV format.

    Args:
        df_ndti: NDTI timeseries
        df_ndci: NDCI timeseries

    Returns:
        CSV file as bytes
    """
    # Merge on date
    df_merged = df_ndti[['date', 'ndti']].copy()
    df_merged.columns = ['date', 'turbidity_ndti']

    if not df_ndci.empty:
        df_ndci_cols = df_ndci[['date', 'ndci']].copy()
        df_ndci_cols.columns = ['date', 'chlorophyll_ndci']
        df_merged = df_merged.merge(df_ndci_cols, on='date', how='outer')
    else:
        df_merged['chlorophyll_ndci'] = None

    # Add status columns
    from modules.water_quality import categorize_status

    df_merged['turbidity_status'] = df_merged['turbidity_ndti'].apply(
        lambda x: categorize_status(x, 'turbidity')[0] if pd.notna(x) else 'N/A'
    )
    df_merged['chlorophyll_status'] = df_merged['chlorophyll_ndci'].apply(
        lambda x: categorize_status(x, 'chlorophyll')[0] if pd.notna(x) else 'N/A'
    )

    # Sort by date
    df_merged = df_merged.sort_values('date')

    # Convert to CSV
    csv_buffer = io.StringIO()
    df_merged.to_csv(csv_buffer, index=False)

    return csv_buffer.getvalue().encode()


def export_aoi_geojson(geometry_dict: Dict[str, Any], properties: Dict[str, Any] = None) -> str:
    """
    Export Area of Interest as GeoJSON.

    Args:
        geometry_dict: GeoJSON geometry dict (from ee.Geometry)
        properties: Optional properties dict

    Returns:
        GeoJSON string
    """
    if properties is None:
        properties = {
            'name': 'Area of Interest',
            'type': 'water_quality_aoi'
        }

    feature = {
        'type': 'Feature',
        'geometry': geometry_dict,
        'properties': properties
    }

    return json.dumps({
        'type': 'FeatureCollection',
        'features': [feature]
    }, indent=2)


def export_analysis_summary(
    summary_data: Dict,
    aoi_geometry: Dict = None,
    time_range: tuple = None
) -> str:
    """
    Export comprehensive analysis summary as JSON.

    Args:
        summary_data: Status summary dict
        aoi_geometry: Optional GeoJSON geometry
        time_range: Optional tuple of (start_date, end_date)

    Returns:
        JSON string
    """
    export_data = {
        'metadata': {
            'type': 'WaterWatch Analysis Summary',
            'version': '1.0'
        },
        'analysis': summary_data
    }

    if time_range:
        export_data['metadata']['date_range'] = {
            'start': str(time_range[0]),
            'end': str(time_range[1])
        }

    if aoi_geometry:
        export_data['aoi'] = aoi_geometry

    return json.dumps(export_data, indent=2, default=str)


def create_csv_download_button(df_ndti: pd.DataFrame, df_ndci: pd.DataFrame) -> bytes:
    """
    Create CSV export for download button.

    Args:
        df_ndti: NDTI timeseries
        df_ndci: NDCI timeseries

    Returns:
        CSV bytes
    """
    return export_timeseries_csv(df_ndti, df_ndci)


def create_geojson_download(geometry_dict: Dict) -> str:
    """
    Create GeoJSON export for download button.

    Args:
        geometry_dict: GeoJSON geometry

    Returns:
        GeoJSON string
    """
    return export_aoi_geojson(geometry_dict)
