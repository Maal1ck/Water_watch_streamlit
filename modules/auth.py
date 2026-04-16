"""Google Earth Engine Authentication Module"""
import os
import json
import ee
import streamlit as st
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


@st.cache_resource
def initialize_gee():
    """Initialize Google Earth Engine with appropriate credentials."""
    try:
        # Check if already authenticated
        ee.data.getInfo()
        return True
    except:
        pass

    # Try Service Account authentication from file path in .env
    service_account_path = os.getenv('GEE_SERVICE_ACCOUNT_JSON')
    if service_account_path:
        try:
            # Convert to Path object and resolve it
            sa_path = Path(service_account_path)
            if sa_path.exists():
                # Load and parse the service account JSON
                with open(sa_path, 'r') as f:
                    service_account_info = json.load(f)

                # Create credentials and initialize
                credentials = ee.ServiceAccountCredentials(
                    email=service_account_info['client_email'],
                    key_data=service_account_info['private_key']
                )
                ee.Initialize(credentials)
                return True
            else:
                st.warning(f"Service account file not found at: {sa_path}")
        except Exception as e:
            st.error(f"Service Account authentication failed: {e}")
            return False

    # Try Streamlit Secrets (Service Account JSON as secret)
    try:
        if 'gee_service_account' in st.secrets:
            service_account = st.secrets['gee_service_account']
            credentials = ee.ServiceAccountCredentials(
                email=service_account['client_email'],
                key_data=service_account['private_key']
            )
            ee.Initialize(credentials)
            return True
    except Exception as e:
        st.warning(f"Streamlit secrets auth failed: {e}")

    # If no credentials found, warn user
    st.error("⚠️ GEE credentials not configured. Please set GEE_SERVICE_ACCOUNT_JSON in .env or add service account to Streamlit secrets.")
    return False


def check_gee_connection():
    """Check if GEE is properly initialized."""
    try:
        ee.data.getInfo()
        return True
    except:
        return False
