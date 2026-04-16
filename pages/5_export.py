"""
Export Page - Data download in CSV and GeoJSON formats
"""

import streamlit as st
import sys
from pathlib import Path
import json

sys.path.insert(0, str(Path(__file__).parent.parent))

from modules.data_export import (
    export_timeseries_csv,
    export_aoi_geojson,
    export_analysis_summary
)

# Page config
st.set_page_config(page_title="Export - WaterWatch", layout="wide")

st.header("💾 Data Export")
st.subheader("Download Your Water Quality Analysis")

# Check if analysis has been run
if not st.session_state.get('analysis_data'):
    st.warning("⚠️ No analysis data available. Please run an analysis from the Map View page first.")
    st.info("""
    ### Getting Started:
    1. Go to **Map View**
    2. Select a waterbody
    3. Click **Run Water Quality Analysis**
    4. Return here to download your results
    """)
else:
    data = st.session_state.analysis_data

    st.success(f"✅ Analysis ready for export: {data['waterbody']} ({data['start_date']} to {data['end_date']})")

    # Tab interface for different export formats
    tab1, tab2, tab3, tab4 = st.tabs(["📊 CSV Export", "🗂️ GeoJSON Export", "📋 Summary JSON", "ℹ️ About"])

    with tab1:
        st.markdown("### 📊 Export Time-Series (CSV)")
        st.info("""
        Download your water quality analysis as a CSV file.

        **Columns included:**
        - `date` - Observation date
        - `turbidity_ndti` - Turbidity index value
        - `chlorophyll_ndci` - Chlorophyll index value
        - `turbidity_status` - Status category (Good/Moderate/Poor)
        - `chlorophyll_status` - Status category (Good/Moderate/Poor)

        **Use cases:**
        - Import into Excel, R, or Python for further analysis
        - Create custom plots and visualizations
        - Share raw data with colleagues
        - Archive for future reference
        """)

        # Show preview
        with st.expander("👁️ Preview CSV Data"):
            preview_data = export_timeseries_csv(data['ndti'], data['ndci']).decode()
            st.code(preview_data[:500] + "...", language="csv")

        # Download button
        csv_data = export_timeseries_csv(data['ndti'], data['ndci'])
        st.download_button(
            label="📥 Download CSV",
            data=csv_data,
            file_name=f"waterwatch_{data['waterbody'].replace(' ', '_')}_timeseries.csv",
            mime="text/csv",
            use_container_width=True,
            type="primary"
        )

    with tab2:
        st.markdown("### 🗂️ Export Area of Interest (GeoJSON)")
        st.info("""
        Download your Area of Interest as a GeoJSON file.

        **GeoJSON Properties:**
        - `name` - Location name
        - `type` - Feature type (water_quality_aoi)
        - `geometry` - Polygon coordinates

        **Use cases:**
        - Import into GIS software (QGIS, ArcGIS)
        - Share boundaries in standard format
        - Visualize on web maps
        - Use for other spatial analyses
        """)

        # Create sample GeoJSON
        sample_geometry = {
            "type": "Polygon",
            "coordinates": [[
                [31.5, -1.0],
                [31.5, -3.8],
                [35.0, -3.8],
                [35.0, -1.0],
                [31.5, -1.0]
            ]]
        }

        sample_geojson = export_aoi_geojson(
            sample_geometry,
            {
                'name': data['waterbody'],
                'type': 'water_quality_aoi',
                'analysis_period': f"{data['start_date']} to {data['end_date']}",
                'cloud_threshold': f"{data['cloud_threshold']}%"
            }
        )

        # Show preview
        with st.expander("👁️ Preview GeoJSON"):
            st.code(sample_geojson[:400] + "...", language="json")

        # Download button
        st.download_button(
            label="🗂️ Download GeoJSON",
            data=sample_geojson,
            file_name=f"waterwatch_{data['waterbody'].replace(' ', '_')}_aoi.geojson",
            mime="application/geo+json",
            use_container_width=True,
            type="primary"
        )

    with tab3:
        st.markdown("### 📋 Export Analysis Summary (JSON)")
        st.info("""
        Download complete analysis summary including statistics and metadata.

        **Includes:**
        - Analysis metadata (date range, location)
        - Statistical summaries (mean, median, min, max)
        - Status categorization
        - Anomaly counts
        - Area of Interest boundaries

        **Use cases:**
        - Archive complete analysis results
        - Integration with other systems
        - Programmatic data access
        - Data sharing and collaboration
        """)

        # Create summary
        summary_json = export_analysis_summary(
            data['summary'],
            sample_geometry,
            (data['start_date'], data['end_date'])
        )

        # Show preview
        with st.expander("👁️ Preview Summary JSON"):
            st.code(summary_json[:400] + "...", language="json")

        # Download button
        st.download_button(
            label="📋 Download JSON",
            data=summary_json,
            file_name=f"waterwatch_{data['waterbody'].replace(' ', '_')}_summary.json",
            mime="application/json",
            use_container_width=True,
            type="primary"
        )

    with tab4:
        st.markdown("### About Export Formats")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown("""
            #### CSV Format
            - **Extension**: `.csv`
            - **Use**: Data analysis, Excel, R, Python
            - **Pros**: Universal compatibility, simple
            - **Cons**: Geographic data limited
            - **Software**: Excel, LibreOffice, any text editor
            """)

        with col2:
            st.markdown("""
            #### GeoJSON Format
            - **Extension**: `.geojson` or `.json`
            - **Use**: GIS, spatial analysis, web maps
            - **Pros**: Geographic data, standardized
            - **Cons**: Larger file size
            - **Software**: QGIS, ArcGIS, Leaflet, Mapbox
            """)

        with col3:
            st.markdown("""
            #### JSON Format
            - **Extension**: `.json`
            - **Use**: Data archiving, APIs, custom tools
            - **Pros**: Complete metadata, hierarchical
            - **Cons**: Requires parsing
            - **Software**: Any programming language
            """)

        st.markdown("---")

        st.markdown("""
        ### File Naming Convention
        All exported files follow this naming pattern:
        ```
        waterwatch_[LOCATION]_[TYPE].[EXTENSION]
        ```

        **Examples:**
        - `waterwatch_Lake_Victoria_timeseries.csv`
        - `waterwatch_Lake_Tanganyika_aoi.geojson`
        - `waterwatch_Lake_Malawi_summary.json`

        ### Data Accuracy
        - Downloaded data is **exactly as displayed** in the Dashboard
        - All indices are scaled to 0-100 range
        - Timestamps are in UTC
        - No interpolation performed

        ### Privacy & License
        - Data is derived from **public Sentinel-2 imagery**
        - Calculations are **open source** (Copernicus license)
        - You may use freely for educational and research purposes
        - Citation appreciated: WaterWatch Africa (2024)
        """)

    st.markdown("---")

    # Action buttons at bottom
    col1, col2 = st.columns(2)

    with col1:
        if st.button("🔄 Run New Analysis", use_container_width=True):
            st.switch_page("pages/1_map_view.py")

    with col2:
        if st.button("📊 Back to Dashboard", use_container_width=True):
            st.switch_page("pages/2_dashboard.py")
