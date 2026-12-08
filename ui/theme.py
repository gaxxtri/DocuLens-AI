from string import Template

import streamlit as st


PALETTE = {
    "ice_cold": "#a0d2eb",
    "freeze_purple": "#e5eaf5",
    "medium_purple": "#d0bdf4",
    "purple_pain": "#8458B3",
    "heavy_purple": "#a28089",
}
TEXT_COLOR = "#30283b"
SURFACE = "#ffffff"

THEME_CSS = Template("""
<style>
    .stApp {
        background: $freeze_purple;
        color: $text_color;
    }

    [data-testid="stAppViewContainer"] {
        background: $freeze_purple;
    }

    [data-testid="stSidebar"] > div:first-child {
        background: $surface;
        border-right: 1px solid $medium_purple;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        border-radius: 10px;
        padding: 0.35rem 0.55rem;
        transition: background-color 120ms ease;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
        background: $medium_purple;
        color: $text_color;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
        background: $freeze_purple;
    }

    [data-testid="stFileUploaderDropzone"] {
        border: 1px dashed $purple_pain;
        border-radius: 16px;
        background: $surface;
    }

    [data-testid="stFileUploaderDropzone"]:hover {
        border-color: $ice_cold;
        background: $freeze_purple;
    }

    [data-testid="stBaseButton-primary"] {
        background: $purple_pain;
        border-color: $purple_pain;
        color: $surface;
    }

    [data-testid="stBaseButton-primary"]:hover {
        background: $medium_purple;
        border-color: $medium_purple;
        color: $text_color;
    }

    [data-testid="stVerticalBlockBorderWrapper"] {
        border-color: $medium_purple;
        border-radius: 16px;
        box-shadow: 0 3px 14px rgba(48, 40, 59, 0.06);
    }

    [data-testid="stChatMessage"] {
        border: 1px solid $medium_purple;
        border-radius: 16px;
        background: $surface;
    }

    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
        border-left: 4px solid $purple_pain;
        background: $freeze_purple;
    }

    [data-testid="stProgressBar"] > div > div {
        background: $purple_pain;
    }

    h1, h2, h3 {
        letter-spacing: -0.025em;
    }

    h2::before {
        content: "";
        display: inline-block;
        width: 4px;
        height: 1em;
        margin-right: 0.55rem;
        border-radius: 4px;
        background: $heavy_purple;
        vertical-align: -0.12em;
    }

    @media (max-width: 640px) {
        [data-testid="stAppViewContainer"] .main .block-container {
            padding-left: 1rem;
            padding-right: 1rem;
        }
    }
</style>
""").substitute(
    **PALETTE,
    text_color=TEXT_COLOR,
    surface=SURFACE,
)


def apply_global_theme() -> None:
    st.markdown(THEME_CSS, unsafe_allow_html=True)
