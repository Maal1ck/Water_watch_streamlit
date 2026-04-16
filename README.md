# WaterWatch Africa 💧

A real-time water quality analysis dashboard powered by Google Earth Engine and Sentinel-2 satellite imagery.

## Overview

WaterWatch Africa monitors water quality across major African waterbodies (and globally) by analyzing two key water quality indices:

- **Turbidity (NDTI)** - Measures suspended sediments and particle concentration
- **Chlorophyll (NDCI)** - Detects algae and phytoplankton concentration

The application uses Copernicus Sentinel-2 satellite data at 10-20m resolution, updated approximately every 5 days.

## Features

✨ **Interactive Features**
- 🗺️ Select predefined waterbodies or define custom areas of interest
- 📊 Dual-metric real-time analysis (Turbidity & Chlorophyll)
- 📈 Time-series visualization with trend analysis
- ⚠️ Anomaly detection using statistical analysis
- 🎨 Map layer visualization with custom colormaps
- 📋 Status categorization (Good/Moderate/Poor)

📥 **Export Capabilities**
- CSV export for further analysis
- GeoJSON export for GIS applications
- JSON export of complete analysis summary

🔬 **Scientific Documentation**
- Built-in methodology section explaining indices
- Sentinel-2 band information and calibration notes
- Limitations and validation requirements

## Tech Stack

- **Frontend/UI**: Streamlit
- **Satellite Data**: Google Earth Engine (Sentinel-2 Level 2A)
- **Maps**: Folium + Streamlit-Folium
- **Visualization**: Plotly
- **Data Processing**: Pandas, GeoPandas
- **Authentication**: Google Cloud (Service Account or OAuth)

## Quick Start

### Prerequisites

- Python 3.8+
- Google Cloud Project with Earth Engine API enabled
- Earth Engine access (register at https://signup.earthengine.google.com)
- ~2GB RAM recommended

### Installation

1. **Clone/Download the repository**
   ```bash
   cd water_watch_streamlit
   ```

2. **Create a virtual environment (recommended)**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure authentication**

   **Option A: Service Account (Recommended)**
   - Create a Service Account in Google Cloud Console
   - Generate a JSON key
   - Register at https://signup.earthengine.google.com/#!/service_accounts
   - Create `.env` file in project root:
     ```
     GEE_SERVICE_ACCOUNT_JSON=/path/to/service-account-key.json
     ```

   **Option B: OAuth (Browser Login)**
   - Create OAuth 2.0 credentials in Google Cloud Console
   - Add `http://localhost:8501/auth/callback` to Authorized Redirect URIs
   - Create `.env` file:
     ```
     GOOGLE_CLIENT_ID=your-client-id.apps.googleusercontent.com
     GOOGLE_CLIENT_SECRET=your-client-secret
     APP_URL=http://localhost:8501
     ```

5. **Run the application**
   ```bash
   streamlit run app.py
   ```

6. **Open in browser**
   - Navigate to http://localhost:8501
   - Select a waterbody and run analysis!

## Usage Guide

### 1. Map View
- Select a predefined waterbody or prepare custom boundaries
- Set your analysis date range (default: last 30 days)
- Adjust cloud threshold (higher = filter more cloudy images)
- Click **Run Water Quality Analysis**

### 2. Dashboard
- View current water quality metrics
- Examine time-series charts with dual indices
- Review statistical summaries
- Check status distribution

### 3. Advanced Analysis
- Explore monthly/seasonal trends
- Identify anomalies in the data
- View status distribution breakdown
- Access detailed data tables

### 4. Methodology
- Learn about NDTI (Turbidity) calculations
- Understand NDCI (Chlorophyll) index
- Review Sentinel-2 sensor specifications
- Check limitations and validation notes

### 5. Export
- Download CSV for data analysis
- Export GeoJSON for GIS work
- Download analysis summary as JSON

## Project Structure

```
water_watch_streamlit/
├── app.py                           # Main Streamlit entry point
├── pages/
│   ├── 1_map_view.py               # Interactive satellite map
│   ├── 2_dashboard.py              # Analytics dashboard
│   ├── 3_analysis.py               # Advanced analysis & trends
│   ├── 4_methodology.py            # Scientific documentation
│   └── 5_export.py                 # Data export tools
├── modules/
│   ├── auth.py                     # GEE authentication
│   ├── gee_processor.py            # NDTI/NDCI calculations
│   ├── water_quality.py            # Statistical analysis
│   ├── visualization.py            # Plotly charts
│   └── data_export.py              # CSV/GeoJSON export
├── config/
│   └── predefined_waters.py        # Waterbody definitions
├── requirements.txt                 # Python dependencies
├── .env.example                    # Environment template
└── README.md                       # This file
```

## Water Quality Indices

### Turbidity (NDTI)

**Formula**: `NDTI = (B4 - B3) / (B4 + B3)`

- **B4**: Red band (665 nm)
- **B3**: Green band (560 nm)

**Status:**
- 🟢 **Good** (0-25): Clear water, minimal sediment
- 🟡 **Moderate** (25-50): Some particles, moderate sediment
- 🔴 **Poor** (50-100): High sediment, significant impact

### Chlorophyll (NDCI)

**Formula**: `NDCI = (B5 - B4) / (B5 + B4)`

- **B5**: Red Edge band (705 nm)
- **B4**: Red band (665 nm)

**Status:**
- 🟢 **Good** (0-30): Low algae, healthy system
- 🟡 **Moderate** (30-60): Elevated algae, eutrophication risk
- 🔴 **Poor** (60-100): Severe bloom potential

## Data Source

**Satellite**: Copernicus Sentinel-2
- **Resolution**: 10-20m multispectral
- **Temporal**: ~5 days at equator
- **Update**: Continuous global coverage
- **Access**: Free via Google Earth Engine

## Verification & Testing

### Local Testing
1. Start the app: `streamlit run app.py`
2. Go to Map View → Select Lake Victoria
3. Run analysis (takes 30-60 seconds first time)
4. Verify Dashboard shows time-series charts
5. Export CSV and check formats

### Troubleshooting

**"GEE credentials not configured"**
- Check .env file exists
- Verify path to service account JSON is correct
- Ensure service account email is registered at signup.earthengine.google.com

**"No data found"**
- Check date range (should have satellite passes in that period)
- Verify cloud threshold isn't too low
- Try a different waterbody or date range

**"Slow performance"**
- First run is slower (GEE cache warming)
- Large date ranges take longer
- Cloud threshold affects processing time

## Limitations & Disclaimers

⚠️ **Important Notes**

- **Not for regulatory use** - Requires validation against ground measurements
- **Research & educational use only** unless verified
- **Turbidity saturation** - Indices may saturate in very turbid water
- **Chlorophyll limitations** - Not sensitive to all algae types
- **Cloud coverage** - Tropical regions have frequent cloud cover
- **Relative comparisons** - Better for trends than absolute values

Always ground-truth satellite data with in-situ water samples for critical applications.

## Citation

If using WaterWatch Africa in research, please cite:

```
WaterWatch Africa (2024). Satellite-based water quality monitoring dashboard.
Data source: Copernicus Sentinel-2, processed via Google Earth Engine.
```

## Contributing

Contributions welcome! Areas for enhancement:
- [ ] Custom drawing tools for AOI definition
- [ ] Multi-location comparison
- [ ] Real-time alert system
- [ ] Mobile app version
- [ ] Additional water quality indices (NDVI, etc.)
- [ ] ML-based classification
- [ ] Integration with USGS databases

## Support & Issues

For questions or issues:
1. Check the Methodology page for scientific details
2. Review troubleshooting section above
3. Verify your GEE credentials are configured
4. Check Google Earth Engine documentation: https://developers.google.com/earth-engine

## License

This project uses:
- **Sentinel-2 data**: Copernicus License (free, open)
- **Google Earth Engine**: Free tier available
- **Code**: MIT License (open source)

## Acknowledgments

- European Space Agency (ESA) for Sentinel-2 mission
- Google for Earth Engine platform
- Copernicus Program for open satellite data
- Scientific community for water quality indices research

## Version History

- **v1.0** (2024-04-15): Initial release
  - Core NDTI/NDCI analysis
  - Dashboard and visualization
  - Data export capabilities
  - Methodology documentation

---

**Built with ❤️ for water quality monitoring in Africa and beyond**

![Sentinel-2](https://img.shields.io/badge/Sentinel--2-007AFF?style=flat-square&logo=esa)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat-square&logo=streamlit)
![Google Earth Engine](https://img.shields.io/badge/Earth%20Engine-4285F4?style=flat-square&logo=google)
