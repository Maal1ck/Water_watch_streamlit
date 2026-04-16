"""
Analysis Page - Advanced trends and anomaly detection
"""

import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from modules.visualization import create_monthly_trend_chart, create_anomaly_chart
from modules.water_quality import detect_anomalies, compute_monthly_averages

# Page config
st.set_page_config(page_title="Analysis - WaterWatch", layout="wide")

st.header("📈 Advanced Analysis")
st.subheader("Seasonal Trends, Anomalies, and Detailed Insights")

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

    # Header
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Location", data['waterbody'])
    with col2:
        st.metric("Period", f"{data['start_date']} to {data['end_date']}")

    # Tabs for different analyses
    tab1, tab2, tab3, tab4 = st.tabs(["📉 Trends", "⚠️ Anomalies", "📊 Distribution", "📋 Details"])

    with tab1:
        st.markdown("### Monthly Average Trends")
        st.info("Visualize seasonal patterns and long-term trends in water quality metrics.")

        fig_trends = create_monthly_trend_chart(data['ndti'], data['ndci'])
        st.plotly_chart(fig_trends, use_container_width=True)

        st.markdown("#### Trend Analysis Summary")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### Turbidity Trend")
            monthly_ndti = compute_monthly_averages(data['ndti'], 'ndti')

            if not monthly_ndti.empty:
                first_month = monthly_ndti.iloc[0]['mean']
                last_month = monthly_ndti.iloc[-1]['mean']
                trend = last_month - first_month

                if trend < 0:
                    trend_text = "📈 Improvement (decreasing turbidity)"
                    trend_color = "green"
                elif trend > 0:
                    trend_text = "📉 Degradation (increasing turbidity)"
                    trend_color = "red"
                else:
                    trend_text = "➡️ Stable (no significant change)"
                    trend_color = "blue"

                st.markdown(f"**Trend**: {trend_text}")
                st.markdown(f"**Change**: {trend:+.2f} NDTI units")
                st.markdown(f"**First Month Avg**: {first_month:.2f}")
                st.markdown(f"**Last Month Avg**: {last_month:.2f}")

        with col2:
            st.markdown("#### Chlorophyll Trend")
            monthly_ndci = compute_monthly_averages(data['ndci'], 'ndci')

            if not monthly_ndci.empty:
                first_month = monthly_ndci.iloc[0]['mean']
                last_month = monthly_ndci.iloc[-1]['mean']
                trend = last_month - first_month

                if trend < 0:
                    trend_text = "📈 Improvement (decreasing algae)"
                    trend_color = "green"
                elif trend > 0:
                    trend_text = "📉 Degradation (increasing algae)"
                    trend_color = "red"
                else:
                    trend_text = "➡️ Stable (no significant change)"
                    trend_color = "blue"

                st.markdown(f"**Trend**: {trend_text}")
                st.markdown(f"**Change**: {trend:+.2f} NDCI units")
                st.markdown(f"**First Month Avg**: {first_month:.2f}")
                st.markdown(f"**Last Month Avg**: {last_month:.2f}")

    with tab2:
        st.markdown("### Anomaly Detection")
        st.info("Values more than 2 standard deviations from the mean are highlighted as anomalies.")

        # Anomaly threshold selector
        threshold = st.slider("Anomaly Sensitivity (Std Dev)", 1.0, 4.0, 2.0, 0.5)

        # Detect anomalies
        ndti_anomalies = detect_anomalies(data['ndti'], 'ndti', threshold)
        ndci_anomalies = detect_anomalies(data['ndci'], 'ndci', threshold)

        # Display anomalies
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### Turbidity Anomalies")
            anom_count_ndti = ndti_anomalies['is_anomaly'].sum()
            st.metric("Anomalies Detected", anom_count_ndti)

            if anom_count_ndti > 0:
                anomalies_df = ndti_anomalies[ndti_anomalies['is_anomaly']][['date', 'ndti']].copy()
                anomalies_df.columns = ['Date', 'Turbidity Value']
                anomalies_df['Date'] = anomalies_df['Date'].dt.strftime('%Y-%m-%d')
                st.dataframe(anomalies_df, use_container_width=True)

        with col2:
            st.markdown("#### Chlorophyll Anomalies")
            anom_count_ndci = ndci_anomalies['is_anomaly'].sum()
            st.metric("Anomalies Detected", anom_count_ndci)

            if anom_count_ndci > 0:
                anomalies_df = ndci_anomalies[ndci_anomalies['is_anomaly']][['date', 'ndci']].copy()
                anomalies_df.columns = ['Date', 'Chlorophyll Value']
                anomalies_df['Date'] = anomalies_df['Date'].dt.strftime('%Y-%m-%d')
                st.dataframe(anomalies_df, use_container_width=True)

        # Anomaly chart
        st.markdown("#### Anomaly Timeline")
        fig_anomalies = create_anomaly_chart(data['ndti'], data['ndci'])
        st.plotly_chart(fig_anomalies, use_container_width=True)

    with tab3:
        st.markdown("### Status Distribution Analysis")

        from modules.visualization import create_status_distribution_chart
        from modules.water_quality import categorize_status
        import pandas as pd

        fig_dist = create_status_distribution_chart(data['ndti'], data['ndci'])
        st.plotly_chart(fig_dist, use_container_width=True)

        # Summary statistics
        st.markdown("#### Distribution Summary")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Turbidity Status Breakdown**")
            ndti_statuses = [categorize_status(v, 'turbidity')[0] for v in data['ndti']['ndti'].dropna()]
            status_counts = pd.Series(ndti_statuses).value_counts()

            for status in ['Good', 'Moderate', 'Poor']:
                count = status_counts.get(status, 0)
                pct = (count / len(ndti_statuses) * 100) if ndti_statuses else 0
                status_emoji = {'Good': '✅', 'Moderate': '⚠️', 'Poor': '❌'}.get(status, '❓')
                st.markdown(f"{status_emoji} **{status}**: {count} observations ({pct:.1f}%)")

        with col2:
            st.markdown("**Chlorophyll Status Breakdown**")
            ndci_statuses = [categorize_status(v, 'chlorophyll')[0] for v in data['ndci']['ndci'].dropna()]
            status_counts = pd.Series(ndci_statuses).value_counts()

            for status in ['Good', 'Moderate', 'Poor']:
                count = status_counts.get(status, 0)
                pct = (count / len(ndci_statuses) * 100) if ndci_statuses else 0
                status_emoji = {'Good': '✅', 'Moderate': '⚠️', 'Poor': '❌'}.get(status, '❓')
                st.markdown(f"{status_emoji} **{status}**: {count} observations ({pct:.1f}%)")

    with tab4:
        st.markdown("### Detailed Data Tables")

        # Data info
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Turbidity Observations", len(data['ndti']))
        with col2:
            st.metric("Chlorophyll Observations", len(data['ndci']))

        # NDTI data table
        st.markdown("#### Turbidity Time Series Data")
        ndti_display = data['ndti'].copy()
        ndti_display.columns = ['Date', 'Turbidity Index']
        ndti_display['Date'] = ndti_display['Date'].dt.strftime('%Y-%m-%d')
        st.dataframe(ndti_display, use_container_width=True)

        # NDCI data table
        st.markdown("#### Chlorophyll Time Series Data")
        ndci_display = data['ndci'].copy()
        ndci_display.columns = ['Date', 'Chlorophyll Index']
        ndci_display['Date'] = ndci_display['Date'].dt.strftime('%Y-%m-%d')
        st.dataframe(ndci_display, use_container_width=True)

    st.markdown("---")
    if st.button("🔄 Run New Analysis", use_container_width=True):
        st.switch_page("pages/1_map_view.py")
