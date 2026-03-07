import logging
import streamlit as st


def setup_logger():
    """Project-wide logging configuration."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    return logging.getLogger(__name__)


def apply_custom_styling():
    """Apply a clean, minimal UI styling to the Streamlit app."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
        }

        /* Clean sidebar */
        section[data-testid="stSidebar"] {
            background-color: #1a1a2e !important;
            border-right: 1px solid #2a2a3e !important;
        }

        /* Sidebar buttons */
        section[data-testid="stSidebar"] .stButton > button {
            border-radius: 8px !important;
            font-size: 0.85rem !important;
            padding: 0.5rem 0.8rem !important;
            text-align: left !important;
        }

        /* Chat bubbles */
        .stChatMessage {
            border-radius: 12px !important;
            padding: 0.8rem 1rem !important;
            margin-bottom: 0.5rem !important;
        }

        /* Chat input */
        .stChatInput > div {
            border-radius: 12px !important;
        }

        /* Source badge */
        .source-badge {
            display: inline-block;
            background: #f0f0f5;
            border: 1px solid #e0e0e5;
            border-radius: 6px;
            padding: 0.2rem 0.5rem;
            font-size: 0.78rem;
            color: #555;
            margin-right: 0.3rem;
            margin-top: 0.4rem;
        }

        /* Active doc indicator */
        .active-doc {
            display: inline-flex;
            align-items: center;
            gap: 0.3rem;
            background: #e8f5e9;
            border: 1px solid #c8e6c9;
            border-radius: 6px;
            padding: 0.25rem 0.6rem;
            font-size: 0.8rem;
            color: #2e7d32;
        }
        </style>
        """,
        unsafe_allow_html=True
    )