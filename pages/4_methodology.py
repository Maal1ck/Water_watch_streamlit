"""
Methodology Page - Scientific documentation
"""

import streamlit as st

# Page config
st.set_page_config(page_title="Methodology - WaterWatch", layout="wide")

st.header("📚 Methodology")
st.subheader("Scientific Background and Data Sources")

# Main content
st.markdown("""
## 🔬 Water Quality Indices

WaterWatch Africa uses two key spectral indices to monitor water quality from satellite imagery:

### 1. **Normalized Difference Turbidity Index (NDTI)**

#### Definition
```
NDTI = (Band 4 - Band 3) / (Band 4 + Band 3)
```

Where:
- **Band 4** = Red light (665 nm) - NIR reflection
- **Band 3** = Green light (560 nm) - Absorbed by suspended particles

#### Physical Meaning
- **Turbidity** measures suspended sediments and particles in water
- High turbidity reduces light penetration and affects aquatic ecosystems
- Sources: erosion, agricultural runoff, urban stormwater, algal blooms

#### Index Range
- Scaled to 0-100 for visualization
- **0-25**: Clear water (Good) ✅
- **25-50**: Moderate turbidity (Moderate) ⚠️
- **50-100**: High turbidity (Poor) ❌

#### Applications
- Tracking erosion and sedimentation
- Monitoring urban runoff impact
- Identifying pollution hotspots
- Detecting heavy rainfall events

---

### 2. **Normalized Difference Chlorophyll Index (NDCI)**

#### Definition
```
NDCI = (Band 5 - Band 4) / (Band 5 + Band 4)
```

Where:
- **Band 5** = Red Edge (705 nm) - Chlorophyll peak absorption
- **Band 4** = Red light (665 nm) - Reference band

#### Physical Meaning
- **Chlorophyll-a** indicates phytoplankton and algae concentration
- Proxy for primary productivity and potential eutrophication
- Sources: nutrient pollution, excess phosphorus/nitrogen, climate warming

#### Index Range
- Scaled to 0-100 for visualization
- **0-30**: Low algae concentration (Good) ✅
- **30-60**: Moderate algae bloom (Moderate) ⚠️
- **60-100**: Severe algae bloom potential (Poor) ❌

#### Applications
- Detecting algal blooms
- Monitoring nutrient pollution
- Assessing eutrophication risk
- Climate change impact assessment

---

## 🛰️ Data Source: Copernicus Sentinel-2

### Satellite Mission
- **Mission**: Copernicus Sentinel-2
- **Operator**: European Space Agency (ESA)
- **Availability**: Free and open access via Google Earth Engine
- **Status**: Operational constellation (2A and 2B)

### Sensor Specifications

| Parameter | Value |
|-----------|-------|
| **Spatial Resolution** | 10-20m (depends on band) |
| **Temporal Resolution** | 5 days (at equator) |
| **Swath Width** | 290 km |
| **Spectral Bands** | 13 multispectral bands |
| **Radiometric Depth** | 12-bit |
| **Coverage** | Global, updated continuously |

### Relevant Bands for Water Quality

| Band | Wavelength | Resolution | Use |
|------|-----------|-----------|-----|
| **B3 (Green)** | 560 nm | 10m | Turbidity calculation |
| **B4 (Red)** | 665 nm | 10m | NDTI & NDCI calculation |
| **B5 (Red Edge)** | 705 nm | 20m | Chlorophyll detection |
| **B1 (Coastal)** | 443 nm | 60m | Aerosol correction |
| **B7 (NIR)** | 783 nm | 20m | Vegetation indices |
| **B8 (NIR)** | 842 nm | 10m | Vegetation monitoring |
| **B9 (SWIR)** | 945 nm | 60m | Cloud detection |
| **B10 (SWIR)** | 1375 nm | 60m | Cloud detection |
| **B11 (SWIR)** | 1610 nm | 20m | Water body mapping |
| **B12 (SWIR)** | 2190 nm | 20m | Vegetation types |

---

## 🔧 Data Processing Pipeline

### Step 1: Image Collection
- Filter Sentinel-2 Level 2A (atmospherically corrected) images
- Select images within user-defined date range
- Cloud masking (filter by CLOUDY_PIXEL_PERCENTAGE)

### Step 2: Index Calculation
- Extract Red (B4), Green (B3), and Red Edge (B5) bands
- Apply NDTI formula: (B4 - B3) / (B4 + B3)
- Apply NDCI formula: (B5 - B4) / (B5 + B4)
- Clamp values to [-1, 1] and scale to [0, 100]

### Step 3: Spatial Aggregation
- Compute mean value within Area of Interest (AOI)
- Quality assessment (flag null/invalid pixels)
- Reduce to single time-series value per image

### Step 4: Temporal Analysis
- Sort observations chronologically
- Compute statistics (mean, median, min, max, std dev)
- Detect anomalies (>2 standard deviations)
- Compute monthly/seasonal averages

### Step 5: Visualization
- Create time-series plots with dual axes
- Generate status distribution histograms
- Visualize heatmaps on satellite background

---

## ⚠️ Limitations & Considerations

### Cloud Coverage
- Clouds block satellite observations
- Cloud removal may introduce interpolation errors
- Tropical regions have higher cloud cover

### Turbidity Saturation
- NDTI may saturate in very turbid waters (>100 NTU)
- Empirical calibration needed for absolute accuracy
- Relative comparisons more reliable than absolute values

### Chlorophyll Limitations
- NDCI sensitive to Colored Dissolved Organic Matter (CDOM)
- Red tide algae (some species) may not be visible
- Subsurface blooms won't be detected

### Validation
- Raw indices are NOT calibrated to physical units
- Need in-situ water samples for validation
- Best used for **relative comparisons** and **trend detection**

### Spatial Resolution
- 10-20m resolution may miss small features
- Suitable for lakes; coarse for small streams
- Coastal areas affected by shallow water artifacts

---

## 📊 Status Categorization

### Turbidity Status
| Status | Range | Interpretation |
|--------|-------|-----------------|
| ✅ **Good** | 0-25 | Clear water, minimal sediment |
| ⚠️ **Moderate** | 25-50 | Some particles, moderate sediment |
| ❌ **Poor** | 50-100 | High sediment, significant impact |

### Chlorophyll Status
| Status | Range | Interpretation |
|--------|-------|-----------------|
| ✅ **Good** | 0-30 | Low algae, healthy system |
| ⚠️ **Moderate** | 30-60 | Elevated algae, eutrophication risk |
| ❌ **Poor** | 60-100 | Severe bloom, ecological stress |

---

## 🔗 References & Further Reading

### Key Papers
- Gitelson et al. (2008) - Red Edge-based assessment of chlorophyll
- Nechad et al. (2010) - Suspended sediment algorithms for MERIS
- Dekker et al. (2002) - Remote sensing of inland water quality

### Data Sources
- **Google Earth Engine**: https://earthengine.google.com
- **ESA Sentinel-2**: https://sentinel.esa.int
- **USGS Landsat**: https://www.usgs.gov/landsat

### Learn More
- Sentinel-2 User Handbook: https://sentinel.esa.int/documents/247904/685211/Sentinel-2+User+Handbook
- Google Earth Engine Documentation: https://developers.google.com/earth-engine
- Water Quality Remote Sensing: https://coastalwiki.org/article/Remote_sensing_for_water_quality

---

## 📝 Citation

If you use WaterWatch Africa in your research, please cite:

```
WaterWatch Africa (2024). Satellite-based water quality monitoring dashboard.
Available at: [dashboard_url]
Data source: Copernicus Sentinel-2, processed via Google Earth Engine
```

---

## 💬 Disclaimer

- **Not for regulatory use** without ground validation
- **Research and educational use only** without verification
- Always compare satellite data with in-situ measurements
- Results are approximations; actual conditions may vary

---
""", unsafe_allow_html=False)

# Additional info boxes
st.markdown("---")

col1, col2 = st.columns(2)

with col1:
    st.info("""
    ### 🌍 Why Water Quality Matters

    - **Ecosystem Health**: Aquatic life depends on water quality
    - **Human Health**: Drinking & recreational water safety
    - **Agriculture**: Irrigation water for food production
    - **Climate**: Water systems are climate indicators
    - **Economics**: Fisheries, tourism, hydropower
    """)

with col2:
    st.success("""
    ### 🚀 WaterWatch Features

    - Real-time satellite monitoring
    - Multi-index water quality assessment
    - Anomaly detection & trend analysis
    - Seasonal pattern visualization
    - Data export capabilities
    - Global coverage (Sentinel-2)
    """)
