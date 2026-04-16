"""
WaterWatch Africa - Water Quality Analysis Dashboard
A Streamlit application for monitoring water quality using Google Earth Engine
"""

import streamlit as st
import sys
from pathlib import Path

# Add modules to path
sys.path.insert(0, str(Path(__file__).parent))

from modules.auth import initialize_gee, check_gee_connection

# Configure Streamlit
st.set_page_config(
    page_title="WaterWatch Africa",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'gee_initialized' not in st.session_state:
    st.session_state.gee_initialized = False

if 'aoi_geometry' not in st.session_state:
    st.session_state.aoi_geometry = None

if 'analysis_data' not in st.session_state:
    st.session_state.analysis_data = None

if 'selected_waterbody' not in st.session_state:
    st.session_state.selected_waterbody = None

# Custom CSS for dark theme
st.markdown("""
    <style>
    /* Dark theme styling */
    :root {
        --primary-color: #00CED1;
        --secondary-color: #2ECC71;
        --warning-color: #F39C12;
        --danger-color: #E74C3C;
        --background-dark: #0A1119;
        --surface-dark: #161B22;
    }

    /* Header styling */
    .header-main {
        background: linear-gradient(135deg, #00CED1 0%, #2ECC71 100%);
        padding: 30px;
        border-radius: 10px;
        margin-bottom: 20px;
    }

    .header-main h1 {
        color: white;
        margin: 0;
        font-size: 2.5em;
    }

    .header-main p {
        color: rgba(255, 255, 255, 0.9);
        margin: 5px 0 0 0;
        font-size: 1.1em;
    }

    /* Status indicator */
    .status-indicator {
        display: inline-block;
        width: 12px;
        height: 12px;
        border-radius: 50%;
        margin-right: 8px;
    }

    .status-good {
        background-color: #2ECC71;
    }

    .status-moderate {
        background-color: #F39C12;
    }

    .status-poor {
        background-color: #E74C3C;
    }

    /* Stats card styling */
    .stat-card {
        background-color: #161B22;
        padding: 20px;
        border-radius: 8px;
        border-left: 4px solid #00CED1;
        margin-bottom: 15px;
    }

    .stat-card-value {
        font-size: 2em;
        font-weight: bold;
        color: #00CED1;
        margin: 10px 0;
    }

    .stat-card-label {
        color: #8B949E;
        font-size: 0.9em;
        text-transform: uppercase;
    }
    </style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
    <div class="header-main">
        <h1>💧 WaterWatch Africa</h1>
        <p>Real-time Water Quality Analysis Dashboard</p>
    </div>
""", unsafe_allow_html=True)

# Initialize GEE on first load
if not st.session_state.gee_initialized:
    with st.spinner("Initializing Google Earth Engine..."):
        if initialize_gee():
            st.session_state.gee_initialized = True
        else:
            st.error("⚠️ Failed to initialize GEE. Please check your credentials.")

# Sidebar
with st.sidebar:
    st.markdown("### 📊 WaterWatch Africa v1.0")

    # GEE Connection Status
    if check_gee_connection():
        st.success("✅ GEE Connected")
    else:
        st.error("❌ GEE Not Connected")

    st.markdown("---")

    # Navigation
    st.markdown("### 🗂️ Navigation")
    st.markdown("""
    - **Map View** - Interactive satellite map with drawing tools
    - **Dashboard** - Time-series analysis and statistics
    - **Analysis** - Advanced trends and anomalies
    - **Methodology** - Scientific documentation
    - **Export** - Download data in CSV/GeoJSON
    """)

    st.markdown("---")

    # Quick Info
    st.markdown("### ℹ️ About WaterWatch")
    st.info("""
    WaterWatch Africa monitors water quality across African waterbodies using
    Sentinel-2 satellite imagery and Google Earth Engine.

    We track:
    - **Turbidity (NDTI)** - Suspended sediments
    - **Chlorophyll (NDCI)** - Algae concentration

    Data is updated with new satellite passes (every ~5 days).
    """)

    st.markdown("---")

    # Footer
    st.markdown("""
    <div style='text-align: center; color: #8B949E; font-size: 0.8em; margin-top: 50px;'>
    <p>Built with Streamlit, Google Earth Engine, and Sentinel-2 imagery</p>
    <p>Powered by Copernicus & ESA</p>
    </div>
    """, unsafe_allow_html=True)

# Main content
if st.session_state.gee_initialized:
    st.markdown("""
    ### Welcome to WaterWatch Africa

    This dashboard provides real-time monitoring of water quality across major African waterbodies
    and beyond. Using Sentinel-2 satellite imagery and advanced remote sensing techniques, we
    track two key indicators:

    - **Turbidity (NDTI)**: Measures suspended sediment levels (lower is better)
    - **Chlorophyll (NDCI)**: Detects algae and phytoplankton (lower is better)

    #### Getting Started:
    1. Go to the **Map View** page to select a waterbody or draw your own area of interest
    2. View real-time analysis on the **Dashboard**
    3. Explore advanced trends on the **Analysis** page
    4. Export your data using the **Export** tool

    Use the sidebar to navigate between pages. Enjoy exploring! 🌊
    """)

    # Display key statistics
    st.markdown("#### Latest Satellite Data")
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(label="Satellite", value="Sentinel-2", delta="L2A Data")

    with col2:
        st.metric(label="Resolution", value="10-20m", delta="Multispectral")

    with col3:
        st.metric(label="Update Frequency", value="~5 days", delta="Per location")

else:
    st.error("GEE initialization failed. Please check your configuration.")
