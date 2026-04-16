"""Google Earth Engine Processing Module for Water Quality Indices"""
import ee
import streamlit as st
from datetime import datetime, timedelta
import pandas as pd
import numpy as np




@st.cache_data(ttl=3600)
def calculate_ndti(_geometry_dict, start_date, end_date, cloud_threshold):
    """Calculates Normalized Difference Turbidity Index (B4 - B3) / (B4 + B3)"""
    
    try:
        coords = _geometry_dict['coordinates'][0]
        ee_geometry = ee.Geometry.Polygon(coords)
    except Exception:
        ee_geometry = ee.Geometry(_geometry_dict)

    s2 = ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED") \
        .filterBounds(ee_geometry) \
        .filterDate(start_date, end_date) \
        .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', cloud_threshold))

    def process_image(image):
        ndti = image.normalizedDifference(['B4', 'B3']).rename('ndti')
        
        mean_dict = ndti.reduceRegion(
            reducer=ee.Reducer.mean(),
            geometry=ee_geometry,
            scale=10, 
            maxPixels=1e9,
            bestEffort=True
        )
        
        timestamp = ee.Date(image.get('system:time_start')).format('YYYY-MM-dd')
        
        return ee.Feature(None, {
            'date': timestamp,  # Changed to lowercase 'date'
            'ndti': mean_dict.get('ndti')
        })

    features = s2.map(process_image).getInfo()['features']
    
    data = []
    for f in features:
        props = f['properties']
        if props.get('ndti') is not None: 
            data.append({'date': props.get('date'), 'ndti': props.get('ndti')})

    if not data:
        return pd.DataFrame(columns=['date', 'ndti'])

    df = pd.DataFrame(data)
    df['date'] = pd.to_datetime(df['date'])
    return df.sort_values('date').reset_index(drop=True)


@st.cache_data(ttl=3600)
def calculate_ndci(_geometry_dict, start_date, end_date, cloud_threshold):
    """Calculates Normalized Difference Chlorophyll Index (B5 - B4) / (B5 + B4)"""
    
    try:
        coords = _geometry_dict['coordinates'][0]
        ee_geometry = ee.Geometry.Polygon(coords)
    except Exception:
        ee_geometry = ee.Geometry(_geometry_dict)

    s2 = ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED") \
        .filterBounds(ee_geometry) \
        .filterDate(start_date, end_date) \
        .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', cloud_threshold))

    def process_image(image):
        ndci = image.normalizedDifference(['B5', 'B4']).rename('ndci')
        
        mean_dict = ndci.reduceRegion(
            reducer=ee.Reducer.mean(),
            geometry=ee_geometry,
            scale=20, 
            maxPixels=1e9,
            bestEffort=True
        )
        
        timestamp = ee.Date(image.get('system:time_start')).format('YYYY-MM-dd')
        
        return ee.Feature(None, {
            'date': timestamp,  # Changed to lowercase 'date'
            'ndci': mean_dict.get('ndci')
        })

    features = s2.map(process_image).getInfo()['features']
    
    data = []
    for f in features:
        props = f['properties']
        if props.get('ndci') is not None:
            data.append({'date': props.get('date'), 'ndci': props.get('ndci')})

    if not data:
        return pd.DataFrame(columns=['date', 'ndci'])

    df = pd.DataFrame(data)
    df['date'] = pd.to_datetime(df['date'])
    return df.sort_values('date').reset_index(drop=True)
def get_map_layer_ndti(_geometry, date_str, cloud_threshold=20):
    """
    Generate RGB visualization of Turbidity (NDTI) for a specific date.

    Args:
        _geometry: ee.Geometry object
        date_str: Date in YYYY-MM-DD format
        cloud_threshold: Max cloud coverage percentage

    Returns:
        Visualization parameters dict for folium
    """
    try:
        # Get image for the specified date
        date = ee.Date(date_str)

        s2 = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED') \
            .filterBounds(_geometry) \
            .filterDate(date, date.advance(1, 'day')) \
            .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', cloud_threshold)) \
            .first()

        if s2 is None:
            # Use median of surrounding 30 days
            s2 = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED') \
                .filterBounds(_geometry) \
                .filterDate(date.advance(-15, 'day'), date.advance(15, 'day')) \
                .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', cloud_threshold)) \
                .median()

        # Calculate NDTI
        red = s2.select('B4').float()
        green = s2.select('B3').float()
        ndti = (red.subtract(green)).divide(red.add(green))

        # Scale to 0-100
        ndti_scaled = ndti.multiply(50).add(50).clamp(0, 100)

        # Create visualization
        viz_params = {
            'min': 0,
            'max': 100,
            'palette': ['blue', 'cyan', 'green', 'yellow', 'red']
        }

        # Get map ID
        map_id = ee.Image(ndti_scaled).getMapId(viz_params)
        return map_id

    except Exception as e:
        st.error(f"NDTI map layer error: {e}")
        return None


def get_map_layer_ndci(_geometry, date_str, cloud_threshold=20):
    """
    Generate RGB visualization of Chlorophyll (NDCI) for a specific date.

    Args:
        _geometry: ee.Geometry object
        date_str: Date in YYYY-MM-DD format
        cloud_threshold: Max cloud coverage percentage

    Returns:
        Visualization parameters dict for folium
    """
    try:
        # Get image for the specified date
        date = ee.Date(date_str)

        s2 = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED') \
            .filterBounds(_geometry) \
            .filterDate(date, date.advance(1, 'day')) \
            .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', cloud_threshold)) \
            .first()

        if s2 is None:
            # Use median of surrounding 30 days
            s2 = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED') \
                .filterBounds(_geometry) \
                .filterDate(date.advance(-15, 'day'), date.advance(15, 'day')) \
                .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', cloud_threshold)) \
                .median()

        # Calculate NDCI
        red_edge = s2.select('B5').float()
        red = s2.select('B4').float()
        ndci = (red_edge.subtract(red)).divide(red_edge.add(red))

        # Scale to 0-100
        ndci_scaled = ndci.multiply(50).add(50).clamp(0, 100)

        # Create visualization
        viz_params = {
            'min': 0,
            'max': 100,
            'palette': ['purple', 'blue', 'cyan', 'green', 'yellow']
        }

        # Get map ID
        map_id = ee.Image(ndci_scaled).getMapId(viz_params)
        return map_id

    except Exception as e:
        st.error(f"NDCI map layer error: {e}")
        return None
