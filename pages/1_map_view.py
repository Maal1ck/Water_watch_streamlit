import streamlit as st
import folium
from folium.plugins import Draw
from streamlit_folium import st_folium
from datetime import datetime, timedelta
import sys
from pathlib import Path

# Ensure root directory is in path
sys.path.insert(0, str(Path(__file__).parent.parent))

from modules.gee_processor import calculate_ndti, calculate_ndci
from modules.water_quality import get_status_summary
from config.predefined_waters import get_waterbody_list, get_waterbody_geometry

st.set_page_config(page_title="Map View - WaterWatch", layout="wide")
st.header("🗺️ Map View")

col_controls, col_map = st.columns([1, 3])

with col_controls:
    st.markdown("### 📍 Location")
    location_mode = st.radio("Mode:", ["Predefined Waterbody", "Custom Draw"])
    
    geometry_dict = None
    center_lat, center_lon = 0.0, 20.0
    zoom_level = 4
    
    if location_mode == "Predefined Waterbody":
        waterbodies = get_waterbody_list()
        selected_waterbody = st.selectbox("Select:", waterbodies)
        st.session_state.selected_waterbody = selected_waterbody
        bounds = get_waterbody_geometry(selected_waterbody)
        if bounds:
            geometry_dict = bounds
            coords = bounds['coordinates'][0]
            center_lat = sum(c[1] for c in coords) / len(coords)
            center_lon = sum(c[0] for c in coords) / len(coords)
            zoom_level = 8
    else:
        st.info("Draw a shape on the map to define an area.")
        if st.session_state.get('drawn_geometry'):
            geometry_dict = st.session_state.drawn_geometry
            coords = geometry_dict['coordinates'][0]
            center_lat = sum(c[1] for c in coords) / len(coords)
            center_lon = sum(c[0] for c in coords) / len(coords)
            zoom_level = 8

    st.markdown("### ⚙️ Parameters")
    start_date = st.date_input("Start Date", value=datetime.now() - timedelta(days=30))
    end_date = st.date_input("End Date", value=datetime.now())
    cloud_threshold = st.slider("Cloud Threshold (%)", 0, 100, 20, 5)

    if st.button("▶️ Run Analysis", type="primary", use_container_width=True):
        if geometry_dict:
            with st.spinner("Analyzing data via Earth Engine..."):
                start_str = start_date.strftime("%Y-%m-%d")
                end_str = end_date.strftime("%Y-%m-%d")
                
                # --- DEBUGGING BLOCK ---
                try:
                    import ee
                    coords = geometry_dict['coordinates'][0]
                    ee_geom = ee.Geometry.Polygon(coords)
                    
                    # Check raw images before ANY cloud filtering
                    raw_collection = ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED") \
                        .filterBounds(ee_geom) \
                        .filterDate(start_str, end_str)
                    
                    raw_count = raw_collection.size().getInfo()
                    
                    # Check images AFTER cloud filtering
                    filtered_collection = raw_collection.filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', cloud_threshold))
                    filtered_count = filtered_collection.size().getInfo()
                    
                    if raw_count == 0:
                        st.error(f"🛑 CRITICAL: GEE found 0 raw satellite passes between {start_str} and {end_str}. Try expanding your date range to 3-6 months!")
                    elif filtered_count == 0:
                        st.warning(f"☁️ CLOUD BLOCKED: GEE found {raw_count} images, but ALL of them were cloudier than {cloud_threshold}%. Increase your cloud threshold!")
                    else:
                        st.info(f"✅ Found {filtered_count} valid images (out of {raw_count} total passes). Calculating indices...")
                except Exception as e:
                    st.error(f"Debug check failed: {e}")
                # -----------------------

                # Run the actual calculation
                try:
                    df_ndti = calculate_ndti(geometry_dict, start_str, end_str, cloud_threshold)
                    df_ndci = calculate_ndci(geometry_dict, start_str, end_str, cloud_threshold)
                    
                    if not df_ndti.empty:
                        st.session_state.analysis_data = {
                            'ndti': df_ndti, 'ndci': df_ndci,
                            'summary': get_status_summary(df_ndti, df_ndci),
                            'start_date': start_str, 'end_date': end_str,
                            'waterbody': st.session_state.selected_waterbody or "Custom Area"
                        }
                        st.success("✅ Analysis Complete! Check the Dashboard page.")
                    else:
                        st.error("❌ Data calculated, but all values were empty. Ensure your polygon is drawn over WATER and is large enough.")
                except Exception as e:
                    st.error(f"Analysis Error: {str(e)}")
        else:
            st.error("Please select or draw a location.")
            
    if st.button("🔄 Clear Drawing", use_container_width=True):
        st.session_state.drawn_geometry = None
        st.rerun()

with col_map:
    m = folium.Map(location=[center_lat, center_lon], zoom_start=zoom_level, tiles="OpenStreetMap")
    folium.TileLayer(
        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
        attr="Esri", name="Satellite", overlay=False
    ).add_to(m)

    draw = Draw(export=False, position='topleft', draw_options={'polygon': True, 'rectangle': True, 'polyline': False, 'circle': False, 'marker': False})
    draw.add_to(m)

    if geometry_dict:
        folium.GeoJson(geometry_dict, name="AOI", style_function=lambda x: {'color': 'blue', 'fillOpacity': 0.2}).add_to(m)

    map_data = st_folium(m, height=600, use_container_width=True, key="main_map")

    if map_data and map_data.get('last_active_drawing'):
        geo = map_data['last_active_drawing'].get('geometry')
        if geo and geo['type'] in ['Polygon', 'Rectangle']:
            st.session_state.drawn_geometry = geo
            st.rerun()