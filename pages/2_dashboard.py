"""
Dashboard Page - Time-series analytics and statistics
"""

import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from modules.visualization import create_timeseries_chart, create_status_distribution_chart
from modules.water_quality import compute_statistics

# Page config
st.set_page_config(page_title="Dashboard - WaterWatch", layout="wide")

st.header("📊 Dashboard")
st.subheader("Water Quality Time-Series Analysis")

# Check if analysis has been run
if not st.session_state.get('analysis_data'):
    st.warning("⚠️ No analysis data available. Please run an analysis from the Map View page first.")
    st.info("""
    ### Getting Started:
    1. Go to **Map View**
    2. Select a waterbody
    3. Click **Run Water Quality Analysis**
    4. Return here to view results
    """)
else:
    data = st.session_state.analysis_data

    # Header info
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Waterbody", data['waterbody'])

    with col2:
        date_range = f"{data['start_date']} to {data['end_date']}"
        st.metric("Analysis Period", date_range)

    with col3:
        st.metric("Last Updated", "Live")

    # Status summary cards
    st.markdown("### 📈 Current Status")

    summary = data['summary']

    col1, col2, col3, col4 = st.columns(4)

    # Turbidity card
    with col1:
        turb_val = summary['turbidity']['current_value']
        turb_status = summary['turbidity']['status']
        status_colors = {'Good': '✅', 'Moderate': '⚠️', 'Poor': '❌'}

        st.markdown(f"""
        <div style='background-color: #1e1e1e; padding: 20px; border-radius: 8px; border-left: 4px solid #00CED1;'>
            <p style='color: #8B949E; margin: 0;'>CURRENT TURBIDITY</p>
            <h2 style='color: #00CED1; margin: 5px 0;'>{turb_val:.2f}</h2>
            <p style='color: #888; margin: 0; font-size: 0.9em;'>Status: {status_colors.get(turb_status, '❓')} {turb_status}</p>
        </div>
        """, unsafe_allow_html=True)

    # Chlorophyll card
    with col2:
        chlo_val = summary['chlorophyll']['current_value']
        chlo_status = summary['chlorophyll']['status']

        st.markdown(f"""
        <div style='background-color: #1e1e1e; padding: 20px; border-radius: 8px; border-left: 4px solid #2ECC71;'>
            <p style='color: #8B949E; margin: 0;'>CURRENT CHLOROPHYLL</p>
            <h2 style='color: #2ECC71; margin: 5px 0;'>{chlo_val:.2f}</h2>
            <p style='color: #888; margin: 0; font-size: 0.9em;'>Status: {status_colors.get(chlo_status, '❓')} {chlo_status}</p>
        </div>
        """, unsafe_allow_html=True)

    # Mean Turbidity card
    with col3:
        turb_mean = summary['turbidity']['mean']
        st.markdown(f"""
        <div style='background-color: #1e1e1e; padding: 20px; border-radius: 8px; border-left: 4px solid #3498db;'>
            <p style='color: #8B949E; margin: 0;'>MEAN TURBIDITY</p>
            <h2 style='color: #3498db; margin: 5px 0;'>{turb_mean:.2f}</h2>
            <p style='color: #888; margin: 0; font-size: 0.9em;'>Average over period</p>
        </div>
        """, unsafe_allow_html=True)

    # Anomaly count card
    with col4:
        total_anomalies = summary['turbidity']['anomaly_count'] + summary['chlorophyll']['anomaly_count']
        st.markdown(f"""
        <div style='background-color: #1e1e1e; padding: 20px; border-radius: 8px; border-left: 4px solid #e74c3c;'>
            <p style='color: #8B949E; margin: 0;'>ANOMALIES DETECTED</p>
            <h2 style='color: #e74c3c; margin: 5px 0;'>{total_anomalies}</h2>
            <p style='color: #888; margin: 0; font-size: 0.9em;'>Across both metrics</p>
        </div>
        """, unsafe_allow_html=True)

    # Time series chart
    st.markdown("### 📉 Water Quality Time Series")

    fig_timeseries = create_timeseries_chart(data['ndti'], data['ndci'])
    st.plotly_chart(fig_timeseries, use_container_width=True)

    # Statistics section
    st.markdown("### 📊 Statistical Summary")

    col1, col2 = st.columns(2)

    # Turbidity statistics
    with col1:
        st.markdown("#### Turbidity (NDTI) Statistics")

        turb_stats = compute_statistics(data['ndti'], 'ndti')

        stat_cols = st.columns(2)

        with stat_cols[0]:
            st.metric("Median", f"{turb_stats['median']:.2f}" if turb_stats['median'] else "N/A", "NDTI")
            st.metric("Minimum", f"{turb_stats['min']:.2f}" if turb_stats['min'] else "N/A", "NDTI")

        with stat_cols[1]:
            st.metric("Mean", f"{turb_stats['mean']:.2f}" if turb_stats['mean'] else "N/A", "NDTI")
            st.metric("Maximum", f"{turb_stats['max']:.2f}" if turb_stats['max'] else "N/A", "NDTI")

        st.metric("Std Dev", f"{turb_stats['std_dev']:.2f}" if turb_stats['std_dev'] else "N/A", "NDTI")
        st.metric("Samples", turb_stats['count'], "observations")

    # Chlorophyll statistics
    with col2:
        st.markdown("#### Chlorophyll (NDCI) Statistics")

        chlo_stats = compute_statistics(data['ndci'], 'ndci')

        stat_cols = st.columns(2)

        with stat_cols[0]:
            st.metric("Median", f"{chlo_stats['median']:.2f}" if chlo_stats['median'] else "N/A", "NDCI")
            st.metric("Minimum", f"{chlo_stats['min']:.2f}" if chlo_stats['min'] else "N/A", "NDCI")

        with stat_cols[1]:
            st.metric("Mean", f"{chlo_stats['mean']:.2f}" if chlo_stats['mean'] else "N/A", "NDCI")
            st.metric("Maximum", f"{chlo_stats['max']:.2f}" if chlo_stats['max'] else "N/A", "NDCI")

        st.metric("Std Dev", f"{chlo_stats['std_dev']:.2f}" if chlo_stats['std_dev'] else "N/A", "NDCI")
        st.metric("Samples", chlo_stats['count'], "observations")

    # Status distribution
    st.markdown("### 📋 Status Distribution")

    fig_status = create_status_distribution_chart(data['ndti'], data['ndci'])
    st.plotly_chart(fig_status, use_container_width=True)

    # Export buttons
    st.markdown("### 💾 Export Options")

    col1, col2 = st.columns(2)

    with col1:
        if st.button("📥 Download CSV", use_container_width=True):
            from modules.data_export import create_csv_download_button
            csv_data = create_csv_download_button(data['ndti'], data['ndci'])
            st.download_button(
                label="Click to download CSV",
                data=csv_data,
                file_name=f"waterwatch_{data['waterbody']}_analysis.csv",
                mime="text/csv"
            )

    with col2:
        if st.button("🗂️ Download GeoJSON", use_container_width=True):
            from modules.data_export import create_geojson_download
            geojson_str = create_geojson_download({'type': 'Polygon', 'coordinates': [[]]})
            st.download_button(
                label="Click to download GeoJSON",
                data=geojson_str,
                file_name=f"waterwatch_{data['waterbody']}_aoi.geojson",
                mime="application/geo+json"
            )

    # Back to Map View
    st.markdown("---")
    if st.button("🗺️ Back to Map View", use_container_width=True):
        st.switch_page("pages/1_map_view.py")
