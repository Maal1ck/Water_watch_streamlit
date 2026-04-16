"""Visualization Module using Plotly"""
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
from typing import Optional


def create_timeseries_chart(df_ndti: pd.DataFrame, df_ndci: pd.DataFrame) -> go.Figure:
    """
    Create dual-axis time series chart for Turbidity and Chlorophyll.

    Args:
        df_ndti: NDTI timeseries DataFrame with 'date' and 'ndti' columns
        df_ndci: NDCI timeseries DataFrame with 'date' and 'ndci' columns

    Returns:
        Plotly figure
    """
    fig = make_subplots(
        rows=1, cols=1,
        specs=[[{"secondary_y": True}]]
    )

    # Add NDTI trace (Turbidity) - left axis
    if not df_ndti.empty:
        fig.add_trace(
            go.Scatter(
                x=df_ndti['date'],
                y=df_ndti['ndti'],
                name='Turbidity (NDTI)',
                mode='lines+markers',
                line=dict(color='#00CED1', width=2),
                fill='tozeroy',
                opacity=0.7
            ),
            secondary_y=False
        )

    # Add NDCI trace (Chlorophyll) - right axis
    if not df_ndci.empty:
        fig.add_trace(
            go.Scatter(
                x=df_ndci['date'],
                y=df_ndci['ndci'],
                name='Chlorophyll (NDCI)',
                mode='lines+markers',
                line=dict(color='#2ECC71', width=2),
                fill='tozeroy',
                opacity=0.7
            ),
            secondary_y=True
        )

    # Update layout
    fig.update_layout(
        title='Water Quality Time Series Analysis',
        hovermode='x unified',
        height=450,
        template='plotly_dark',
        margin=dict(l=0, r=0, t=30, b=0)
    )

    # Update x-axis
    fig.update_xaxes(title_text='Date')

    # Update y-axes
    fig.update_yaxes(title_text='Turbidity Index (NDTI)', secondary_y=False)
    fig.update_yaxes(title_text='Chlorophyll Index (NDCI)', secondary_y=True)

    return fig


def create_monthly_trend_chart(df_ndti: pd.DataFrame, df_ndci: pd.DataFrame) -> go.Figure:
    """
    Create monthly trend chart showing seasonal patterns.

    Args:
        df_ndti: NDTI timeseries
        df_ndci: NDCI timeseries

    Returns:
        Plotly figure
    """
    from modules.water_quality import compute_monthly_averages

    monthly_ndti = compute_monthly_averages(df_ndti, 'ndti')
    monthly_ndci = compute_monthly_averages(df_ndci, 'ndci')

    fig = make_subplots(
        rows=1, cols=1,
        specs=[[{"secondary_y": True}]]
    )

    # Add NDTI monthly average
    if not monthly_ndti.empty:
        fig.add_trace(
            go.Scatter(
                x=monthly_ndti['month_str'],
                y=monthly_ndti['mean'],
                name='Avg Turbidity',
                mode='lines+markers',
                line=dict(color='#00CED1', width=2)
            ),
            secondary_y=False
        )

    # Add NDCI monthly average
    if not monthly_ndci.empty:
        fig.add_trace(
            go.Scatter(
                x=monthly_ndci['month_str'],
                y=monthly_ndci['mean'],
                name='Avg Chlorophyll',
                mode='lines+markers',
                line=dict(color='#2ECC71', width=2)
            ),
            secondary_y=True
        )

    fig.update_layout(
        title='Monthly Average Trends',
        hovermode='x unified',
        height=400,
        template='plotly_dark',
        margin=dict(l=0, r=0, t=30, b=0)
    )

    fig.update_xaxes(title_text='Month')
    fig.update_yaxes(title_text='Turbidity (NDTI)', secondary_y=False)
    fig.update_yaxes(title_text='Chlorophyll (NDCI)', secondary_y=True)

    return fig


def create_status_distribution_chart(df_ndti: pd.DataFrame, df_ndci: pd.DataFrame) -> go.Figure:
    """
    Create pie charts showing status distribution (Good/Moderate/Poor).

    Args:
        df_ndti: NDTI timeseries
        df_ndci: NDCI timeseries

    Returns:
        Plotly figure with subplots
    """
    from modules.water_quality import categorize_status

    # Categorize NDTI values
    ndti_statuses = [categorize_status(v, 'turbidity')[0] for v in df_ndti['ndti'].dropna()]
    ndci_statuses = [categorize_status(v, 'chlorophyll')[0] for v in df_ndci['ndci'].dropna()]

    # Count statuses
    ndti_counts = pd.Series(ndti_statuses).value_counts()
    ndci_counts = pd.Series(ndci_statuses).value_counts()

    # Ensure all categories exist
    for status in ['Good', 'Moderate', 'Poor']:
        if status not in ndti_counts:
            ndti_counts[status] = 0
        if status not in ndci_counts:
            ndci_counts[status] = 0

    # Create subplots
    fig = make_subplots(
        rows=1, cols=2,
        specs=[[{"type": "pie"}, {"type": "pie"}]],
        subplot_titles=('Turbidity Status Distribution', 'Chlorophyll Status Distribution')
    )

    colors = {'Good': '#2ECC71', 'Moderate': '#F39C12', 'Poor': '#E74C3C'}

    # Turbidity pie
    fig.add_trace(
        go.Pie(
            labels=ndti_counts.index,
            values=ndti_counts.values,
            marker=dict(colors=[colors[s] for s in ndti_counts.index]),
            name='Turbidity'
        ),
        row=1, col=1
    )

    # Chlorophyll pie
    fig.add_trace(
        go.Pie(
            labels=ndci_counts.index,
            values=ndci_counts.values,
            marker=dict(colors=[colors[s] for s in ndci_counts.index]),
            name='Chlorophyll'
        ),
        row=1, col=2
    )

    fig.update_layout(
        height=400,
        template='plotly_dark',
        showlegend=True
    )

    return fig


def create_anomaly_chart(df_ndti: pd.DataFrame, df_ndci: pd.DataFrame) -> go.Figure:
    """
    Create scatter plot highlighting anomalies.

    Args:
        df_ndti: NDTI timeseries
        df_ndci: NDCI timeseries

    Returns:
        Plotly figure
    """
    from modules.water_quality import detect_anomalies

    fig = go.Figure()

    # Detect anomalies
    df_ndti_anom = detect_anomalies(df_ndti, 'ndti')
    df_ndci_anom = detect_anomalies(df_ndci, 'ndci')

    # Add normal NDTI points
    normal_ndti = df_ndti_anom[~df_ndti_anom['is_anomaly']]
    if not normal_ndti.empty:
        fig.add_trace(go.Scatter(
            x=normal_ndti['date'],
            y=normal_ndti['ndti'],
            mode='markers',
            name='Turbidity Normal',
            marker=dict(size=6, color='#00CED1', opacity=0.6)
        ))

    # Add anomalous NDTI points
    anom_ndti = df_ndti_anom[df_ndti_anom['is_anomaly']]
    if not anom_ndti.empty:
        fig.add_trace(go.Scatter(
            x=anom_ndti['date'],
            y=anom_ndti['ndti'],
            mode='markers',
            name='Turbidity Anomaly',
            marker=dict(size=10, color='red', symbol='star', opacity=1)
        ))

    # Add normal NDCI points
    normal_ndci = df_ndci_anom[~df_ndci_anom['is_anomaly']]
    if not normal_ndci.empty:
        fig.add_trace(go.Scatter(
            x=normal_ndci['date'],
            y=normal_ndci['ndci'],
            mode='markers',
            name='Chlorophyll Normal',
            marker=dict(size=6, color='#2ECC71', opacity=0.6)
        ))

    # Add anomalous NDCI points
    anom_ndci = df_ndci_anom[df_ndci_anom['is_anomaly']]
    if not anom_ndci.empty:
        fig.add_trace(go.Scatter(
            x=anom_ndci['date'],
            y=anom_ndci['ndci'],
            mode='markers',
            name='Chlorophyll Anomaly',
            marker=dict(size=10, color='orange', symbol='star', opacity=1)
        ))

    fig.update_layout(
        title='Anomaly Detection',
        hovermode='closest',
        height=400,
        template='plotly_dark',
        xaxis_title='Date',
        yaxis_title='Index Value'
    )

    return fig
