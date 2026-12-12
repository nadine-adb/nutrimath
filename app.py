import os
import base64
from urllib.parse import quote
import streamlit as st
from datetime import datetime
from linear_algebra_solver import build_meal_augmented_matrix, solve_rref_with_steps

# --- PAGE CONFIG ---
PAGE_ICON = "nutrimath_logo.png" if os.path.exists("nutrimath_logo.png") else "🍲"
st.set_page_config(
    page_title="NutriMath | Pinoy Meal & Budget Balancer",
    page_icon=PAGE_ICON,
    layout="wide"
)

SINIGANG_IMAGE_PATH = "Sinigang na Baboy.jpg"
LOGO_ICON_PATH = "nutrimath_logo.png"


@st.cache_data(show_spinner=False)
def get_base64_image(image_path: str) -> str:
    """Caches base64 image string in memory so page transitions are instant."""
    if os.path.exists(image_path):
        with open(image_path, "rb") as img_file:
            encoded = base64.b64encode(img_file.read()).decode("utf-8")
            ext = os.path.splitext(image_path)[1].lower().replace(".", "")
            mime = "jpeg" if ext in ["jpg", "jpeg"] else ext
            return f"data:image/{mime};base64,{encoded}"
    return ""


# --- DEFAULT PINOY INGREDIENT DATABASE (Values per 100g) ---
DEFAULT_INGREDIENTS = {
    "Chicken Breast (Manok)":   {"tag": "Main Protein",    "price": 32.0, "calories": 165.0, "protein": 31.0},
    "Pork Lean (Baboy)":        {"tag": "Main Protein",    "price": 36.0, "calories": 195.0, "protein": 26.0},
    "Canned Sardines":          {"tag": "Main Protein",    "price": 18.0, "calories": 185.0, "protein": 21.0},
    "Beef Brisket (Baka)":      {"tag": "Main Protein",    "price": 42.0, "calories": 215.0, "protein": 27.0},
    "Steamed White Rice":       {"tag": "Staple Carb",     "price": 6.0,  "calories": 130.0, "protein": 2.7},
    "Boiled Egg (Itlog)":       {"tag": "Side / Extender", "price": 16.0, "calories": 155.0, "protein": 13.0},
    "Firm Tofu (Tokwa)":        {"tag": "Side / Extender", "price": 12.0, "calories": 76.0,  "protein": 8.0},
    "Taro (Gabi)":              {"tag": "Root Crop",       "price": 12.0, "calories": 112.0, "protein": 1.5},
    "Kangkong (Water Spinach)": {"tag": "Vegetable",       "price": 9.0,  "calories": 19.0,  "protein": 2.6},
    "Eggplant (Talong)":        {"tag": "Vegetable",       "price": 10.0, "calories": 25.0,  "protein": 1.0},
    "Sayote (Chayote)":         {"tag": "Vegetable",       "price": 8.0,  "calories": 19.0,  "protein": 0.8},
    "Sinigang Veggie Mix":      {"tag": "Grouped Veggies", "price": 11.0, "calories": 24.0,  "protein": 1.5},
    "Pinakbet Veggie Mix":      {"tag": "Grouped Veggies", "price": 12.0, "calories": 32.0,  "protein": 1.8},
}

# --- DEFAULT PINOY RECIPE SAMPLES ---
DEFAULT_SAMPLES = {
    "Pork Sinigang Meal": {
        "image": "Sinigang na Baboy.jpg",
        "ingredients": ["Pork Lean (Baboy)", "Taro (Gabi)", "Sinigang Veggie Mix", "Steamed White Rice"],
        "budget": 115.0,
        "seasoning_cost": 15.0,
        "calories": 620.0,
        "protein": 44.0,
        "weight": 500.0,
    },
    "Chicken Adobo Bowl": {
        "image": "Chicken adobo.jpg",
        "ingredients": ["Chicken Breast (Manok)", "Steamed White Rice", "Boiled Egg (Itlog)", "Kangkong (Water Spinach)"],
        "budget": 90.0,
        "seasoning_cost": 10.0,
        "calories": 580.0,
        "protein": 52.0,
        "weight": 450.0,
    },
    "Tokwa't Sardinas": {
        "image": "Sardinas.jpg",
        "ingredients": ["Canned Sardines", "Firm Tofu (Tokwa)", "Steamed White Rice", "Sayote (Chayote)"],
        "budget": 70.0,
        "seasoning_cost": 10.0,
        "calories": 520.0,
        "protein": 38.0,
        "weight": 450.0,
    },
    "Beef Pares Budget": {
        "image": "beef pares.jpg",
        "ingredients": ["Beef Brisket (Baka)", "Steamed White Rice", "Boiled Egg (Itlog)", "Sayote (Chayote)"],
        "budget": 120.0,
        "seasoning_cost": 15.0,
        "calories": 680.0,
        "protein": 50.0,
        "weight": 480.0,
    }
}

# --- SESSION STATE INITIALIZATION ---
if "page" not in st.session_state:
    st.session_state.page = "home"
if "theme_mode" not in st.session_state:
    st.session_state.theme_mode = "light"
if "decimal_places" not in st.session_state:
    st.session_state.decimal_places = 2
if "history" not in st.session_state:
    st.session_state.history = []
if "custom_ingredients" not in st.session_state:
    st.session_state.custom_ingredients = {}
if "custom_samples" not in st.session_state:
    st.session_state.custom_samples = {}
if "budget" not in st.session_state:
    st.session_state.budget = 115.0
if "seasoning_cost" not in st.session_state:
    st.session_state.seasoning_cost = 15.0
if "calories" not in st.session_state:
    st.session_state.calories = 620.0
if "protein" not in st.session_state:
    st.session_state.protein = 44.0
if "weight" not in st.session_state:
    st.session_state.weight = 500.0
if "selected_items" not in st.session_state:
    st.session_state.selected_items = ["Pork Lean (Baboy)", "Taro (Gabi)", "Sinigang Veggie Mix", "Steamed White Rice"]
if "dish_name_input" not in st.session_state:
    st.session_state.dish_name_input = "Pork Sinigang Meal"

ALL_INGREDIENTS = {**DEFAULT_INGREDIENTS, **st.session_state.custom_ingredients}
ALL_SAMPLES = {**DEFAULT_SAMPLES, **st.session_state.custom_samples}


def go_to_page(target: str):
    st.session_state.page = target


def toggle_theme_mode():
    new_theme = "dark" if st.session_state.theme_mode == "light" else "light"
    st.session_state.theme_mode = new_theme
    st.query_params["theme"] = new_theme


def load_sample_into_balancer(sample_name: str, redirect: bool = True):
    info = ALL_SAMPLES[sample_name]
    st.session_state.dish_name_input = sample_name
    st.session_state.selected_items = list(info["ingredients"][:4])
    st.session_state.budget = info["budget"]
    st.session_state.seasoning_cost = info.get("seasoning_cost", 10.0)
    st.session_state.calories = info["calories"]
    st.session_state.protein = info["protein"]
    st.session_state.weight = info["weight"]
    if redirect:
        st.session_state.page = "balancer"


def clear_history_action():
    st.session_state.history = []


def load_history_entry(entry: dict):
    st.session_state.dish_name_input = entry.get("recipe_name", "Custom Meal")
    st.session_state.selected_items = list(entry["ingredients"][:4])
    st.session_state.budget = entry["budget"]
    st.session_state.seasoning_cost = entry.get("seasoning_cost", 10.0)
    st.session_state.calories = entry["calories"]
    st.session_state.protein = entry["protein"]
    st.session_state.weight = entry["weight"]
    st.session_state.page = "balancer"


# --- HANDLE URL QUERY PARAMS (Preserve Theme + Logo -> Home + Sample Card -> Balancer) ---
if "theme" in st.query_params:
    qp_theme = st.query_params["theme"]
    if qp_theme in ("light", "dark"):
        st.session_state.theme_mode = qp_theme

if "nav" in st.query_params:
    if st.query_params["nav"] == "home":
        st.session_state.page = "home"
    del st.query_params["nav"]

if "load_sample" in st.query_params:
    chosen_sample = st.query_params["load_sample"]
    del st.query_params["load_sample"]
    if chosen_sample in ALL_SAMPLES:
        load_sample_into_balancer(chosen_sample, redirect=True)

current_theme = st.session_state.theme_mode
is_dark = (current_theme == "dark")

if is_dark:
    palette = {
        "bg_page": "#181012",
        "bg_card": "#26181B",
        "bg_input": "#211417",
        "bg_soft": "#332024",
        "accent_strip": "#48141A",
        "accent_primary": "#E56570",
        "accent_hover": "#F07A84",
        "accent_soft": "#3D1F24",
        "text_main": "#F8F2F0",
        "text_muted": "#D3C2BF",
        "border_subtle": "#4B3035",
        "grid_line": "rgba(248, 242, 240, 0.04)",
        "bowl_rim": "#361F23",
        "shadow_card": "0 6px 16px rgba(0, 0, 0, 0.32)",
    }
else:
    palette = {
        "bg_page": "#F6F3EE",
        "bg_card": "#FFFFFF",
        "bg_input": "#FFFFFF",
        "bg_soft": "#EFEAE2",
        "accent_strip": "#3A0D12",
        "accent_primary": "#8A242B",
        "accent_hover": "#6F1B21",
        "accent_soft": "#F5E4E5",
        "text_main": "#23191A",
        "text_muted": "#5C504D",
        "border_subtle": "#DFD6CA",
        "grid_line": "rgba(138, 36, 43, 0.045)",
        "bowl_rim": "#2B2524",
        "shadow_card": "0 4px 12px rgba(35, 25, 26, 0.05)",
    }

sinigang_b64 = get_base64_image(SINIGANG_IMAGE_PATH)
logo_icon_b64 = get_base64_image(LOGO_ICON_PATH)
is_home = (st.session_state.page == "home")

if is_home:
    home_bg_rule = f"""
        html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"], section.main {{
            background-color: {palette["bg_page"]} !important;
            background-image:
                linear-gradient(to right, {palette["grid_line"]} 1px, transparent 1px),
                linear-gradient(to bottom, {palette["grid_line"]} 1px, transparent 1px),
                linear-gradient(90deg, {palette["accent_strip"]} 0%, {palette["accent_strip"]} 28%, {palette["bg_page"]} 28%, {palette["bg_page"]} 100%) !important;
            background-size: 40px 40px, 40px 40px, 100% 100% !important;
            color: {palette["text_main"]} !important;
        }}
        [data-testid="stAppViewBlockContainer"], .block-container {{
            background-color: transparent !important;
        }}
        @media (max-width: 900px) {{
            html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"], section.main {{
                background: {palette["bg_page"]} !important;
                background-image: none !important;
                overflow-y: auto !important;
                height: auto !important;
                max-height: none !important;
            }}
        }}
    """
    container_pad_css = """
        padding-top: 3.35rem !important;
        padding-bottom: 1.5rem !important;
    """
else:
    home_bg_rule = f"""
        html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"], section.main {{
            background-color: {palette["bg_page"]} !important;
            background-image: none !important;
            color: {palette["text_main"]} !important;
        }}
        [data-testid="stAppViewBlockContainer"], .block-container {{
            background-color: transparent !important;
        }}
    """
    container_pad_css = """
        padding-top: 3.85rem !important;
        padding-bottom: 1.8rem !important;
    """


# --- MANUAL LIGHT / DARK THEME CSS + FULL TEXT CONTRAST + MOBILE RESPONSIVE ---
st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Manrope:wght@700;800&display=swap');

    :root, html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {{
        --bg-page: {palette["bg_page"]};
        --bg-card: {palette["bg_card"]};
        --bg-input: {palette["bg_input"]};
        --bg-soft: {palette["bg_soft"]};
        --accent-strip: {palette["accent_strip"]};
        --accent-primary: {palette["accent_primary"]};
        --accent-hover: {palette["accent_hover"]};
        --accent-soft: {palette["accent_soft"]};
        --text-main: {palette["text_main"]};
        --text-muted: {palette["text_muted"]};
        --border-subtle: {palette["border_subtle"]};
        --grid-line: {palette["grid_line"]};
        --bowl-rim: {palette["bowl_rim"]};
        --shadow-card: {palette["shadow_card"]};
        color-scheme: {"dark" if is_dark else "light"};
    }}

    html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"], section.main {{
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        color: {palette["text_main"]} !important;
        -webkit-font-smoothing: antialiased;
    }}

    /* GLOBAL STREAMLIT TEXT & HEADING CONTRAST */
    .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h6,
    [data-testid="stHeading"] h1,
    [data-testid="stHeading"] h2,
    [data-testid="stHeading"] h3,
    [data-testid="stHeading"] h4,
    [data-testid="stMarkdownContainer"],
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] li,
    [data-testid="stMarkdownContainer"] strong,
    [data-testid="stWidgetLabel"],
    [data-testid="stWidgetLabel"] p,
    [data-testid="stWidgetLabel"] label,
    [data-testid="stWidgetLabel"] span {{
        color: {palette["text_main"]} !important;
    }}

    [data-testid="stCaptionContainer"],
    [data-testid="stCaptionContainer"] p,
    [data-testid="stCaptionContainer"] span,
    [data-testid="stMarkdownContainer"] small {{
        color: {palette["text_muted"]} !important;
    }}

    [data-testid="stMarkdownContainer"] code {{
        background-color: {palette["bg_soft"]} !important;
        color: {palette["accent_primary"]} !important;
        border: 1px solid {palette["border_subtle"]} !important;
        padding: 2px 6px !important;
        border-radius: 5px !important;
    }}

    [data-testid="stCodeBlock"], [data-testid="stCodeBlock"] pre, [data-testid="stCodeBlock"] code {{
        background-color: {palette["bg_input"]} !important;
        color: {palette["text_main"]} !important;
        border-color: {palette["border_subtle"]} !important;
    }}

    hr {{
        border-color: {palette["border_subtle"]} !important;
    }}

    span[data-testid="stIconMaterial"], .material-symbols-rounded {{
        font-family: 'Material Symbols Rounded' !important;
        font-weight: normal !important;
        font-style: normal !important;
    }}

    header[data-testid="stHeader"],
    div[data-testid="stToolbar"],
    div[data-testid="stDecoration"],
    div[data-testid="stStatusWidget"],
    footer {{
        display: none !important;
    }}
    [data-testid="stHeaderActionElements"], .stMarkdown a[href^="#"] {{
        display: none !important;
    }}

    [data-stale="true"], [data-testid="stVerticalBlock"], .element-container {{
        opacity: 1 !important;
        transition: none !important;
        animation: none !important;
    }}

    {home_bg_rule}

    .block-container {{
        max-width: 1380px !important;
        margin: 0 auto !important;
        {container_pad_css}
        padding-left: clamp(0.85rem, 3vw, 2.5rem) !important;
        padding-right: clamp(0.85rem, 3vw, 2.5rem) !important;
    }}

    /* FROZEN TOP NAVBAR (Desktop) */
    .st-key-top_navbar {{
        position: fixed !important;
        top: 0 !important;
        left: 0 !important;
        right: 0 !important;
        width: 100% !important;
        min-height: 58px !important;
        z-index: 99999 !important;
        background-color: {palette["bg_page"]} !important;
        padding: 8px clamp(0.75rem, 3vw, 3rem) !important;
        border-bottom: 1px solid {palette["border_subtle"]} !important;
    }}

    .st-key-top_navbar div[data-testid="stHorizontalBlock"] {{
        max-width: 1380px !important;
        margin: 0 auto !important;
        align-items: center !important;
        flex-wrap: wrap !important;
    }}

    a.brand-lockup {{
        display: inline-flex;
        align-items: center;
        gap: 9px;
        height: 38px;
        text-decoration: none !important;
        cursor: pointer;
    }}
    a.brand-lockup img {{
        height: 30px;
        width: 30px;
        object-fit: contain;
        display: block;
    }}
    a.brand-lockup span {{
        font-family: 'Manrope', sans-serif !important;
        font-size: 20px;
        font-weight: 800;
        letter-spacing: -0.4px;
        color: {palette["accent_primary"]} !important;
    }}

    /* BUTTONS */
    div.stButton > button {{
        white-space: nowrap !important;
        font-size: 13px !important;
        border-radius: 10px !important;
    }}
    div.stButton > button[kind="primary"] {{
        background-color: {palette["accent_primary"]} !important;
        border: 1px solid {palette["accent_primary"]} !important;
        color: #FFFFFF !important;
        font-weight: 600 !important;
    }}
    div.stButton > button[kind="primary"] p,
    div.stButton > button[kind="primary"] span {{
        color: #FFFFFF !important;
    }}
    div.stButton > button[kind="primary"]:hover {{
        background-color: {palette["accent_hover"]} !important;
        border-color: {palette["accent_hover"]} !important;
    }}
    div.stButton > button[kind="secondary"] {{
        background-color: {palette["bg_card"]} !important;
        border: 1px solid {palette["border_subtle"]} !important;
        color: {palette["text_main"]} !important;
        font-weight: 500 !important;
    }}
    div.stButton > button[kind="secondary"] p,
    div.stButton > button[kind="secondary"] span {{
        color: {palette["text_main"]} !important;
    }}
    div.stButton > button[kind="secondary"]:hover {{
        background-color: {palette["bg_soft"]} !important;
        border-color: {palette["accent_primary"]} !important;
    }}

    /* PINNED BOTTOM FOOTER (Home Page Only) */
    .st-key-bottom_footer_bar {{
        position: fixed !important;
        bottom: 6px !important;
        left: 0 !important;
        right: 0 !important;
        width: 100% !important;
        z-index: 99990 !important;
        padding: 2px 0 !important;
        pointer-events: none;
    }}
    .st-key-bottom_footer_bar div.stButton > button {{
        pointer-events: auto !important;
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
        padding: 2px 10px !important;
        min-height: 22px !important;
    }}
    .st-key-bottom_footer_bar div.stButton > button p {{
        color: {palette["text_muted"]} !important;
        font-size: 12.5px !important;
        text-decoration: underline;
        text-underline-offset: 3px;
    }}

    /* Responsive Sinigang Bowl Photo */
    .bowl-stage-seamless {{
        position: relative;
        width: 100%;
        max-width: 520px;
        height: min(495px, 68vw);
        min-height: 270px;
        display: flex;
        align-items: center;
        justify-content: center;
        margin: 0 auto;
        overflow: visible;
    }}
    .bowl-frame {{
        position: relative;
        width: min(475px, 64vw);
        height: min(475px, 64vw);
        min-width: 240px;
        min-height: 240px;
        border-radius: 50%;
        padding: clamp(8px, 1.4vw, 14px);
        background: {palette["bowl_rim"]};
        box-shadow: 0 20px 42px rgba(0, 0, 0, 0.28);
        z-index: 2;
    }}
    .bowl-frame img {{
        width: 100%;
        height: 100%;
        object-fit: cover;
        border-radius: 50%;
        display: block;
    }}

    .callout-pill {{
        position: absolute;
        background: {palette["bg_card"]} !important;
        color: {palette["text_main"]} !important;
        border: 1px solid {palette["border_subtle"]};
        border-radius: 8px;
        padding: 5px 10px;
        font-size: clamp(10px, 1vw, 11.5px);
        font-weight: 600;
        box-shadow: {palette["shadow_card"]};
        z-index: 4;
        white-space: nowrap;
    }}
    .pill-x1 {{ top: 8%; left: 0; }}
    .pill-x2 {{ top: 8%; right: 0; }}
    .pill-x3 {{ bottom: 8%; left: 0; }}
    .pill-x4 {{ bottom: 8%; right: 0; }}

    .hero-right-wrap {{ padding-top: 0; }}
    .hero-title-editorial {{
        font-family: 'Manrope', sans-serif !important;
        font-size: clamp(28px, 3.4vw, 44px);
        font-weight: 800;
        line-height: 1.08;
        letter-spacing: -1px;
        color: {palette["text_main"]} !important;
        margin-top: 0;
        margin-bottom: 10px;
    }}
    .hero-sub-editorial {{
        font-size: clamp(13.5px, 1.25vw, 15px);
        line-height: 1.5;
        color: {palette["text_muted"]} !important;
        margin-bottom: 16px;
        max-width: 560px;
    }}
    .hero-sub-editorial strong {{
        color: {palette["text_main"]} !important;
    }}

    .sample-cards-grid {{
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 12px;
        margin-top: 8px;
        align-items: stretch;
    }}
    @media (max-width: 1100px) {{
        .sample-cards-grid {{ grid-template-columns: repeat(2, 1fr); }}
    }}
    @media (max-width: 520px) {{
        .sample-cards-grid {{ grid-template-columns: 1fr; }}
    }}

    a.sample-meal-card {{
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        background-color: {palette["bg_card"]} !important;
        border: 1px solid {palette["border_subtle"]};
        border-radius: 14px;
        padding: 11px;
        text-decoration: none !important;
        color: {palette["text_main"]} !important;
        box-shadow: {palette["shadow_card"]};
        transition: transform 0.15s ease, border-color 0.15s ease;
        cursor: pointer;
    }}
    a.sample-meal-card:hover {{
        transform: translateY(-3px);
        border-color: {palette["accent_primary"]};
    }}
    .sample-meal-thumb-box {{
        width: 100%;
        height: 120px;
        border-radius: 10px;
        overflow: hidden;
        margin-bottom: 9px;
        background: {palette["bg_soft"]};
    }}
    .sample-meal-thumb-box img {{
        width: 100%;
        height: 100%;
        object-fit: cover;
        object-position: center;
        display: block;
    }}
    .sample-meal-title {{
        font-size: 12.5px;
        font-weight: 700;
        color: {palette["text_main"]} !important;
        line-height: 1.25;
        margin-bottom: 4px;
        min-height: 30px;
        display: flex;
        align-items: center;
    }}
    .sample-meal-meta {{
        font-size: 11px;
        color: {palette["text_muted"]} !important;
    }}
    .sample-meal-meta strong {{
        color: {palette["accent_primary"]} !important;
        font-weight: 700;
    }}

    .equation-strip-card {{
        margin-top: 14px;
        background-color: {palette["bg_card"]} !important;
        border: 1px solid {palette["border_subtle"]};
        border-radius: 12px;
        padding: 10px 14px;
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        box-shadow: {palette["shadow_card"]};
    }}
    .equation-strip-label {{
        font-size: 10.5px;
        font-weight: 700;
        letter-spacing: 0.7px;
        text-transform: uppercase;
        color: {palette["accent_primary"]} !important;
        white-space: nowrap;
    }}
    .equation-strip-pills {{
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 6px;
    }}
    .eq-chip {{
        background-color: {palette["bg_soft"]} !important;
        color: {palette["text_main"]} !important;
        border: 1px solid {palette["border_subtle"]};
        border-radius: 7px;
        padding: 3px 9px;
        font-size: 11.5px;
        font-weight: 600;
        white-space: nowrap;
    }}

    .compact-steps-grid {{
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 10px;
        margin-bottom: 14px;
    }}
    @media (max-width: 850px) {{
        .compact-steps-grid {{ grid-template-columns: 1fr; }}
    }}
    .compact-step-card {{
        background-color: {palette["bg_card"]} !important;
        border: 1px solid {palette["border_subtle"]};
        border-radius: 10px;
        padding: 9px 12px;
        font-size: 12px;
        line-height: 1.38;
        color: {palette["text_main"]} !important;
    }}
    .compact-step-card strong {{
        font-size: 12.5px;
        color: {palette["text_main"]} !important;
        display: block;
        margin-bottom: 2px;
    }}
    .compact-step-card span {{
        color: {palette["text_muted"]} !important;
    }}

    .clean-card {{
        background-color: {palette["bg_card"]} !important;
        color: {palette["text_main"]} !important;
        padding: 14px 16px;
        border-radius: 12px;
        border: 1px solid {palette["border_subtle"]};
        box-shadow: {palette["shadow_card"]};
        margin-bottom: 10px;
    }}
    .clean-card strong, .clean-card h4 {{
        color: {palette["text_main"]} !important;
    }}
    .clean-card span, .clean-card small, .clean-card p {{
        color: {palette["text_muted"]} !important;
    }}
    .result-card {{
        background-color: {palette["bg_card"]} !important;
        color: {palette["text_main"]} !important;
        padding: 16px 18px;
        border-radius: 14px;
        border: 1px solid {palette["border_subtle"]};
        box-shadow: {palette["shadow_card"]};
    }}
    .result-grams {{
        font-family: 'Manrope', sans-serif !important;
        font-size: 28px;
        font-weight: 800;
        color: {palette["text_main"]} !important;
        line-height: 1.15;
        margin: 4px 0 8px 0;
    }}
    .cost-pill-ok {{
        background-color: {palette["bg_soft"]} !important;
        color: {palette["text_main"]} !important;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
        display: inline-block;
    }}
    .cost-pill-neg {{
        background-color: #4A1C1C !important;
        color: #FFD6D6 !important;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
        display: inline-block;
    }}
    .card-eyebrow {{
        color: {palette["accent_primary"]} !important;
        font-size: 10.5px;
        font-weight: 700;
        letter-spacing: 0.8px;
        text-transform: uppercase;
        margin-bottom: 4px;
    }}
    .badge {{
        background-color: {palette["accent_soft"]} !important;
        color: {palette["accent_primary"]} !important;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 11.5px;
        font-weight: 600;
        display: inline-block;
        margin: 4px 0;
    }}
    .phase-header {{
        background-color: {palette["accent_primary"]} !important;
        color: #FFFFFF !important;
        padding: 8px 14px;
        border-radius: 8px;
        font-weight: 600;
        font-size: 13.5px;
        margin-top: 14px;
        margin-bottom: 8px;
    }}

    /* Inputs, Stepper Buttons, Alerts, Dropdowns & Expanders */
    [data-testid="stTextInput"] div[data-baseweb="input"],
    [data-testid="stNumberInput"] div[data-baseweb="input"],
    [data-testid="stSelectbox"] div[data-baseweb="select"] > div,
    [data-testid="stMultiSelect"] div[data-baseweb="select"] > div {{
        background-color: {palette["bg_input"]} !important;
        color: {palette["text_main"]} !important;
        border: 1px solid {palette["border_subtle"]} !important;
        border-radius: 10px !important;
    }}
    [data-testid="stTextInput"] input,
    [data-testid="stNumberInput"] input,
    [data-testid="stMultiSelect"] input {{
        background-color: {palette["bg_input"]} !important;
        color: {palette["text_main"]} !important;
        -webkit-text-fill-color: {palette["text_main"]} !important;
        caret-color: {palette["text_main"]} !important;
    }}
    [data-testid="stTextInput"] input::placeholder,
    [data-testid="stMultiSelect"] input::placeholder {{
        color: {palette["text_muted"]} !important;
        opacity: 0.75;
    }}
    [data-testid="stNumberInput"] button {{
        background-color: {palette["bg_soft"]} !important;
        color: {palette["text_main"]} !important;
        border-color: {palette["border_subtle"]} !important;
    }}
    div[data-baseweb="popover"],
    div[data-baseweb="popover"] ul,
    div[data-baseweb="popover"] li {{
        background-color: {palette["bg_card"]} !important;
        color: {palette["text_main"]} !important;
    }}
    div[data-baseweb="popover"] li:hover {{
        background-color: {palette["bg_soft"]} !important;
    }}
    div[data-testid="stAlert"],
    div[data-testid="stAlert"] > div {{
        background-color: {palette["bg_soft"]} !important;
        color: {palette["text_main"]} !important;
        border-color: {palette["border_subtle"]} !important;
    }}
    div[data-testid="stAlert"] p,
    div[data-testid="stAlert"] span,
    div[data-testid="stAlert"] div {{
        color: {palette["text_main"]} !important;
    }}
    span[data-baseweb="tag"] {{
        background-color: {palette["accent_primary"]} !important;
        color: #FFFFFF !important;
    }}
    span[data-baseweb="tag"] span {{
        color: #FFFFFF !important;
    }}
    [data-testid="stExpander"],
    [data-testid="stExpander"] details,
    [data-testid="stExpander"] summary,
    [data-testid="stExpander"] summary p,
    [data-testid="stExpander"] summary span {{
        background-color: {palette["bg_card"]} !important;
        color: {palette["text_main"]} !important;
        border-color: {palette["border_subtle"]} !important;
        border-radius: 12px !important;
    }}

    @media (min-width: 901px) {{
        .stApp:has(.bowl-stage-seamless),
        .stApp:has(.bowl-stage-seamless) [data-testid="stMain"] {{
            height: 100vh !important;
            max-height: 100vh !important;
            overflow: hidden !important;
        }}
        .stApp:has(.bowl-stage-seamless) .block-container {{
            padding-bottom: 0 !important;
        }}
        div[data-testid="stHorizontalBlock"]:has(.bowl-stage-seamless) {{
            height: calc(100vh - 94px) !important;
            min-height: 0 !important;
            align-items: center !important;
            margin: 0 !important;
        }}
    }}

    /* MOBILE COMPACT NAVBAR & RESPONSIVE LAYOUT */
    @media (max-width: 900px) {{
        .st-key-top_navbar {{
            position: sticky !important;
            top: 0 !important;
            height: auto !important;
            padding: 6px 10px !important;
        }}
        .st-key-top_navbar div[data-testid="stHorizontalBlock"] {{
            display: grid !important;
            grid-template-columns: repeat(3, 1fr) !important;
            gap: 5px !important;
        }}
        .st-key-top_navbar div[data-testid="stColumn"]:nth-child(2) {{
            display: none !important;
        }}
        .st-key-top_navbar div[data-testid="stColumn"]:nth-child(1) {{
            grid-column: 1 / -1 !important;
            display: flex !important;
            justify-content: center !important;
        }}
        a.brand-lockup {{
            height: 28px !important;
        }}
        a.brand-lockup img {{
            height: 22px !important;
            width: 22px !important;
        }}
        a.brand-lockup span {{
            font-size: 17px !important;
        }}
        .st-key-top_navbar div.stButton > button {{
            padding: 4px 6px !important;
            min-height: 30px !important;
            font-size: 11.5px !important;
        }}
        .block-container {{
            padding-top: 1rem !important;
            padding-bottom: 2.8rem !important;
        }}
        .st-key-bottom_footer_bar {{
            position: static !important;
            margin-top: 12px !important;
        }}
    }}
    </style>
""", unsafe_allow_html=True)


# ==============================================================================
# FROZEN TOP NAVIGATION BAR (Clickable Brand Logo -> Home + Light/Dark Button)
# ==============================================================================
with st.container(key="top_navbar"):
    nav_brand, _, nav_home, nav_bal, nav_hist, nav_faqs, nav_theme, nav_cta = st.columns(
        [1.55, 0.45, 0.8, 0.88, 0.95, 0.75, 0.95, 1.3]
    )

    with nav_brand:
        logo_img_tag = f'<img src="{logo_icon_b64}" alt="NutriMath Logo">' if logo_icon_b64 else ""
        st.markdown(
            f'<a href="?nav=home&theme={current_theme}" target="_self" class="brand-lockup">{logo_img_tag}<span>NutriMath</span></a>',
            unsafe_allow_html=True
        )
    with nav_home:
        st.button(
            "Home",
            key="nav_btn_home",
            type="primary" if st.session_state.page == "home" else "secondary",
            use_container_width=True,
            on_click=go_to_page,
            args=("home",)
        )
    with nav_bal:
        st.button(
            "Balancer",
            key="nav_btn_bal",
            type="primary" if st.session_state.page == "balancer" else "secondary",
            use_container_width=True,
            on_click=go_to_page,
            args=("balancer",)
        )
    with nav_hist:
        hist_label = f"History ({len(st.session_state.history)})" if st.session_state.history else "History"
        st.button(
            hist_label,
            key="nav_btn_hist",
            type="primary" if st.session_state.page == "history" else "secondary",
            use_container_width=True,
            on_click=go_to_page,
            args=("history",)
        )
    with nav_faqs:
        st.button(
            "FAQs",
            key="nav_btn_faqs",
            type="primary" if st.session_state.page == "faqs" else "secondary",
            use_container_width=True,
            on_click=go_to_page,
            args=("faqs",)
        )
    with nav_theme:
        theme_label = "☀️ Light" if is_dark else "🌙 Dark"
        st.button(
            theme_label,
            key="nav_btn_theme",
            type="secondary",
            use_container_width=True,
            on_click=toggle_theme_mode
        )
    with nav_cta:
        st.button(
            "Try Balancer →",
            key="nav_try_btn",
            type="secondary",
            use_container_width=True,
            on_click=go_to_page,
            args=("balancer",)
        )


# ==============================================================================
# VIEW 1: SYMMETRICAL HOMEPAGE (Balanced Top & Bottom Padding, Centered)
# ==============================================================================
if st.session_state.page == "home":
    left_stage, right_hero = st.columns([1.0, 1.1], gap="large")

    with left_stage:
        img_tag = (
            f'<img src="{sinigang_b64}" alt="Pork Sinigang Bowl">'
            if sinigang_b64
            else '<div style="color:#fff;text-align:center;padding-top:140px;">Sinigang na Baboy.jpg</div>'
        )
        st.markdown(
            f'<div class="bowl-stage-seamless">'
            f'<div class="callout-pill pill-x1">Pork Lean: 142.5g</div>'
            f'<div class="callout-pill pill-x2">White Rice: 195.0g</div>'
            f'<div class="callout-pill pill-x3">Taro (Gabi): 68.4g</div>'
            f'<div class="callout-pill pill-x4">Sinigang Veggies: 94.1g</div>'
            f'<div class="bowl-frame">{img_tag}</div>'
            f'</div>',
            unsafe_allow_html=True
        )

    with right_hero:
        st.markdown(
            '<div class="hero-right-wrap">'
            '<div class="hero-title-editorial">Plan every gram.<br>Around your budget &amp; nutrition.</div>'
            '<div class="hero-sub-editorial">'
            'Compute exact ingredient portions in seconds with <strong>4×4 matrix math</strong>. '
            'Perfect cost, calorie, protein, and serving weight balance for Filipino meals.'
            '</div>'
            '</div>',
            unsafe_allow_html=True
        )

        cta_main, cta_badge = st.columns([1.0, 1.0], gap="small")
        with cta_main:
            st.button(
                "Balance Your Meal →",
                key="hero_cta_main",
                type="primary",
                use_container_width=True,
                on_click=go_to_page,
                args=("balancer",)
            )
        with cta_badge:
            st.button(
                "₱115.00 • Sinigang Sample",
                key="hero_cta_sample",
                type="secondary",
                use_container_width=True,
                on_click=load_sample_into_balancer,
                args=("Pork Sinigang Meal", True)
            )

        st.markdown('<div class="card-eyebrow" style="margin-top:18px;">CLICK A SAMPLE MEAL TO OPEN IN BALANCER</div>', unsafe_allow_html=True)

        cards_html = ['<div class="sample-cards-grid">']
        for s_name, s_data in DEFAULT_SAMPLES.items():
            thumb_b64 = get_base64_image(s_data.get("image", ""))
            thumb_html = (
                f'<div class="sample-meal-thumb-box"><img src="{thumb_b64}" alt="{s_name}"></div>'
                if thumb_b64
                else '<div class="sample-meal-thumb-box"></div>'
            )
            encoded_name = quote(s_name)
            cards_html.append(
                f'<a href="?load_sample={encoded_name}&theme={current_theme}" target="_self" class="sample-meal-card">'
                f'<div>{thumb_html}<div class="sample-meal-title">{s_name}</div></div>'
                f'<div class="sample-meal-meta"><strong>₱{s_data["budget"]:.0f}</strong> • {s_data["calories"]:.0f} kcal</div>'
                f'</a>'
            )
        cards_html.append("</div>")
        st.markdown("".join(cards_html), unsafe_allow_html=True)

        st.markdown(
            '<div class="equation-strip-card">'
            '<span class="equation-strip-label">4×4 System Constraints</span>'
            '<div class="equation-strip-pills">'
            '<span class="eq-chip">Budget (₱)</span>'
            '<span class="eq-chip">Calories (kcal)</span>'
            '<span class="eq-chip">Protein (g)</span>'
            '<span class="eq-chip">Serving Weight (g)</span>'
            '</div>'
            '</div>',
            unsafe_allow_html=True
        )

    # PINNED BOTTOM FOOTER (Home Page Only)
    with st.container(key="bottom_footer_bar"):
        f_left, f_center, f_right = st.columns([2.7, 0.6, 2.7])
        with f_center:
            st.button(
                "About Us",
                key="footer_about_btn",
                type="secondary",
                use_container_width=True,
                on_click=go_to_page,
                args=("about",)
            )


# ==============================================================================
# VIEW 2: MEAL & BUDGET BALANCER
# ==============================================================================
elif st.session_state.page == "balancer":
    st.markdown('<div class="card-eyebrow">INTERACTIVE 4×4 SQUARE MATRIX SOLVER</div>', unsafe_allow_html=True)
    st.title("Meal & Budget Balancer")

    st.markdown(
        '<div class="compact-steps-grid">'
        '<div class="compact-step-card">'
        '<div class="card-eyebrow">STEP 01</div>'
        '<strong>Set Budget &amp; Nutrition Limits</strong>'
        '<span>Enter your dish, budget, seasonings allowance, calories, protein, and serving weight.</span>'
        '</div>'
        '<div class="compact-step-card">'
        '<div class="card-eyebrow">STEP 02</div>'
        '<strong>Pick Strictly 4 Core Ingredients</strong>'
        '<span>Select 4 variables (x₁, x₂, x₃, x₄) to construct a strict 4×4 square matrix.</span>'
        '</div>'
        '<div class="compact-step-card">'
        '<div class="card-eyebrow">STEP 03</div>'
        '<strong>Solve via Gauss-Jordan (RREF)</strong>'
        '<span>View exact gram measurements per ingredient and step-by-step REF/RREF reduction.</span>'
        '</div>'
        '</div>',
        unsafe_allow_html=True
    )

    top_col1, top_col2 = st.columns([1.0, 1.0], gap="large")

    with top_col1:
        st.markdown("#### 1. Dish Name & Sample Presets")
        sample_names = list(ALL_SAMPLES.keys())
        s_row1 = st.columns(2, gap="small")
        s_row2 = st.columns(2, gap="small")
        for idx, sample_name in enumerate(sample_names):
            target_col = s_row1[idx] if idx < 2 else s_row2[(idx - 2) % 2]
            with target_col:
                st.button(
                    f"Sample: {sample_name}",
                    use_container_width=True,
                    key=f"sample_{idx}",
                    on_click=load_sample_into_balancer,
                    args=(sample_name, False)
                )

        dish_name = st.text_input(
            "Recipe / Ulam Name",
            key="dish_name_input",
            placeholder="e.g., Pork Sinigang Meal, Chicken Adobo Bowl"
        )

    with top_col2:
        st.markdown("#### 2. Meal Constraints & Targets")
        t_r1_c1, t_r1_c2 = st.columns(2, gap="small")
        with t_r1_c1:
            target_budget = st.number_input("Total Meal Budget (₱)", min_value=15.0, step=5.0, key="budget")
        with t_r1_c2:
            seasoning_cost = st.number_input("Seasonings / Broth (₱)", min_value=0.0, max_value=float(target_budget - 5.0), step=5.0, key="seasoning_cost")

        t_r2_c1, t_r2_c2, t_r2_c3 = st.columns(3, gap="small")
        with t_r2_c1:
            target_calories = st.number_input("Target Calories (kcal)", min_value=50.0, step=25.0, key="calories")
        with t_r2_c2:
            target_protein = st.number_input("Target Protein (g)", min_value=5.0, step=5.0, key="protein")
        with t_r2_c3:
            target_weight = st.number_input("Serving Weight (g)", min_value=100.0, step=50.0, key="weight")

        net_ingredient_budget = max(5.0, float(target_budget) - float(seasoning_cost))
        st.caption(
            f"Net Core Ingredient Budget for 4×4 Matrix: **₱{net_ingredient_budget:.2f}** "
            f"(₱{target_budget:.2f} total − ₱{seasoning_cost:.2f} seasonings/broth)"
        )

    st.markdown("#### 3. Choose Strictly 4 Core Ingredients (4×4 Square Matrix)")

    selected_items = st.multiselect(
        "Select strictly 4 core ingredients (variables x₁, x₂, x₃, x₄):",
        options=list(ALL_INGREDIENTS.keys()),
        max_selections=4,
        key="selected_items"
    )

    if selected_items:
        card_cols = st.columns(4, gap="medium")
        for idx, item in enumerate(selected_items):
            info = ALL_INGREDIENTS[item]
            with card_cols[idx]:
                st.markdown(
                    f'<div class="clean-card">'
                    f'<div class="card-eyebrow">x{idx + 1} • {info["tag"]}</div>'
                    f'<strong style="font-size:14px;">{item}</strong><br>'
                    f'<span class="badge">₱{info["price"]:.0f} / 100g</span><br>'
                    f'<small>{info["calories"]:.0f} kcal • {info["protein"]}g protein</small>'
                    f'</div>',
                    unsafe_allow_html=True
                )

    with st.expander("Need a custom ingredient? Add it here (auto-adds if fewer than 4 are selected)"):
        c1, c2, c3, c4 = st.columns([2, 1, 1, 1], gap="small")
        with c1:
            new_name = st.text_input("Ingredient Name", placeholder="e.g., Bangus Belly or Giniling")
        with c2:
            new_price = st.number_input("Price / 100g (₱)", min_value=1.0, value=25.0, step=1.0)
        with c3:
            new_cal = st.number_input("Calories / 100g", min_value=1.0, value=150.0, step=5.0)
        with c4:
            new_prot = st.number_input("Protein / 100g (g)", min_value=0.1, value=20.0, step=1.0)

        if st.button("Add Ingredient & Display Box"):
            cleaned_name = new_name.strip()
            if not cleaned_name:
                st.warning("Please enter an ingredient name.")
            else:
                if cleaned_name not in ALL_INGREDIENTS:
                    st.session_state.custom_ingredients[cleaned_name] = {
                        "tag": "Custom Item",
                        "price": float(new_price),
                        "calories": float(new_cal),
                        "protein": float(new_prot)
                    }
                if cleaned_name not in st.session_state.selected_items:
                    if len(st.session_state.selected_items) < 4:
                        st.session_state.selected_items.append(cleaned_name)
                        st.success(f"Added '{cleaned_name}' to your 4 core ingredients!")
                    else:
                        st.warning(f"Added '{cleaned_name}', but all 4 slots are full. Remove 1 item above first.")
                else:
                    st.info(f"'{cleaned_name}' is already selected.")

    st.write("")
    btn_col1, btn_col2 = st.columns([3, 1], gap="medium")
    with btn_col1:
        calculate_clicked = st.button("Calculate Exact Portions", type="primary", use_container_width=True)
    with btn_col2:
        save_sample_clicked = st.button("Save Dish as Sample", type="secondary", use_container_width=True)

    if save_sample_clicked:
        final_dish = dish_name.strip()
        if not final_dish:
            st.warning("Please enter a name for your dish first.")
        elif len(selected_items) != 4:
            st.warning("Strictly 4 core ingredients are required before saving your dish as a sample.")
        else:
            st.session_state.custom_samples[final_dish] = {
                "ingredients": list(selected_items),
                "budget": float(target_budget),
                "seasoning_cost": float(seasoning_cost),
                "calories": float(target_calories),
                "protein": float(target_protein),
                "weight": float(target_weight),
            }
            st.success(f"Saved '{final_dish}' to your Pinoy Meal Samples!")

    if calculate_clicked:
        if len(selected_items) != 4:
            st.warning("Strictly 4 core ingredients are required to form a solvable 4×4 square matrix.")
        else:
            aug_matrix = build_meal_augmented_matrix(
                selected_items,
                ALL_INGREDIENTS,
                net_ingredient_budget,
                target_calories,
                target_protein,
                target_weight
            )
            result = solve_rref_with_steps(aug_matrix, decimals=st.session_state.decimal_places)

            st.divider()
            display_dish = dish_name.strip() or "Custom Pinoy Dish"
            st.markdown(f"### 4. Computed Breakdown for: {display_dish}")

            if result["status"] == "inconsistent":
                st.error("No Solution (Inconsistent System): The target constraints conflict mathematically for these four ingredients. Try adjusting your budget, calories, or protein.")
            elif result["status"] == "dependent":
                st.warning("Infinitely Many Solutions (Linearly Dependent System): Two or more selected ingredients have proportional nutritional/price ratios. Swap one ingredient for a different food group.")
            else:
                solutions = result["solutions"]
                has_negative = result["status"] == "negative_portion"

                if has_negative:
                    st.warning("Negative Portion Detected: Hitting these exact targets requires a negative quantity of at least one ingredient. Try increasing your budget or lowering calorie/protein targets.")

                res_cols = st.columns(4, gap="medium")
                core_cost = 0.0
                total_grams = 0.0
                portion_summary = {}

                for idx, item in enumerate(selected_items):
                    grams = solutions[idx] * 100.0
                    cost = solutions[idx] * ALL_INGREDIENTS[item]["price"]
                    core_cost += cost
                    total_grams += grams
                    portion_summary[item] = {"grams": grams, "cost": cost}

                    pill_class = "cost-pill-neg" if grams < 0 else "cost-pill-ok"
                    with res_cols[idx]:
                        st.markdown(
                            f'<div class="result-card">'
                            f'<div class="card-eyebrow">x{idx + 1} • {item}</div>'
                            f'<div class="result-grams">{grams:.1f} g</div>'
                            f'<span class="{pill_class}">Cost: ₱{cost:.2f}</span>'
                            f'</div>',
                            unsafe_allow_html=True
                        )

                st.write("")
                grand_total_cost = core_cost + float(seasoning_cost)
                st.caption(
                    f"Core Ingredients Cost: ₱{core_cost:.2f} + Seasonings/Broth: ₱{seasoning_cost:.2f} "
                    f"= Total Meal Cost: ₱{grand_total_cost:.2f} | Total Core Weight: {total_grams:.1f} g"
                )

                st.session_state.history.insert(0, {
                    "timestamp": datetime.now().strftime("%b %d, %Y • %I:%M %p"),
                    "recipe_name": display_dish,
                    "ingredients": list(selected_items),
                    "budget": target_budget,
                    "seasoning_cost": seasoning_cost,
                    "calories": target_calories,
                    "protein": target_protein,
                    "weight": target_weight,
                    "portions": portion_summary,
                    "status": "Valid Meal Plan" if not has_negative else "Negative Portion"
                })

                with st.expander("View Step-by-Step Gaussian (REF) & Gauss-Jordan (RREF) Solution", expanded=True):
                    row_price, row_cal, row_prot, _ = aug_matrix
                    st.markdown("**1. System of Linear Equations** (where $x_1, x_2, x_3, x_4$ represent 100g serving units):")
                    st.latex(rf"""
                    \begin{{aligned}}
                    {row_price[0]}x_1 + {row_price[1]}x_2 + {row_price[2]}x_3 + {row_price[3]}x_4 &= {net_ingredient_budget:.2f} \quad \text{{(Core Ingredient Budget)}} \\
                    {row_cal[0]}x_1 + {row_cal[1]}x_2 + {row_cal[2]}x_3 + {row_cal[3]}x_4 &= {target_calories:.2f} \quad \text{{(Target Calories)}} \\
                    {row_prot[0]}x_1 + {row_prot[1]}x_2 + {row_prot[2]}x_3 + {row_prot[3]}x_4 &= {target_protein:.2f} \quad \text{{(Target Protein)}} \\
                    100x_1 + 100x_2 + 100x_3 + 100x_4 &= {target_weight:.2f} \quad \text{{(Total Core Weight)}}
                    \end{{aligned}}
                    """)

                    for desc, mat_str in result["initial_steps"]:
                        st.markdown(f"**{desc}**")
                        st.code(mat_str, language="text")

                    st.markdown('<div class="phase-header">Phase 1: Gaussian Elimination (Forward Elimination -> REF)</div>', unsafe_allow_html=True)
                    for step_idx, (desc, mat_str) in enumerate(result["forward_steps"], start=1):
                        st.markdown(f"**Step {step_idx}:** `{desc}`")
                        st.code(mat_str, language="text")

                    st.markdown("**Resulting Row Echelon Form (REF):**")
                    st.code(result["ref_snapshot"], language="text")

                    st.markdown('<div class="phase-header">Phase 2: Gauss-Jordan Elimination (Backward Elimination -> RREF)</div>', unsafe_allow_html=True)
                    for step_idx, (desc, mat_str) in enumerate(result["backward_steps"], start=len(result["forward_steps"]) + 1):
                        st.markdown(f"**Step {step_idx}:** `{desc}`")
                        st.code(mat_str, language="text")

                    st.markdown("**Final Unique Solution Vector (100g units converted to grams):**")
                    sol_lines = [
                        f"x{i+1} ({selected_items[i]}) = {solutions[i]:.4f} units x 100g = {solutions[i]*100:.2f} g"
                        for i in range(4)
                    ]
                    st.code("\n".join(sol_lines), language="text")


# ==============================================================================
# VIEW 3: CALCULATION HISTORY PAGE
# ==============================================================================
elif st.session_state.page == "history":
    h_col1, h_col2 = st.columns([4, 1])
    with h_col1:
        st.markdown('<div class="card-eyebrow">SESSION LOG</div>', unsafe_allow_html=True)
        st.title("Calculation History")
        st.caption("Review or reload your previous meal and budget computations from this session.")
    with h_col2:
        if st.session_state.history:
            st.button(
                "Clear History",
                key="clear_hist_btn",
                use_container_width=True,
                on_click=clear_history_action
            )

    if not st.session_state.history:
        st.info("No calculations recorded yet. Open the Balancer tab and compute a meal plan to save it here.")
    else:
        for idx, entry in enumerate(st.session_state.history):
            portions_text = " • ".join(
                f"{k}: {v['grams']:.1f}g (₱{v['cost']:.2f})"
                for k, v in entry["portions"].items()
            )
            ingredients_text = ", ".join(entry["ingredients"])
            recipe_title = entry.get("recipe_name", "Custom Meal")
            seasoning_val = entry.get("seasoning_cost", 0.0)

            st.markdown(
                f'<div class="clean-card">'
                f'<div style="display:flex; justify-content:space-between; align-items:center;">'
                f'<strong>#{len(st.session_state.history) - idx} • {recipe_title}</strong>'
                f'<span class="badge">{entry["status"]}</span>'
                f'</div>'
                f'<small>{entry["timestamp"]} • {ingredients_text}</small><br><br>'
                f'<strong>Targets:</strong> Total Budget ₱{entry["budget"]:.2f} (Seasonings ₱{seasoning_val:.2f}) | Calories {entry["calories"]:.0f} kcal | Protein {entry["protein"]:.1f}g | Weight {entry["weight"]:.0f}g<br>'
                f'<strong>Computed Portions:</strong> {portions_text}'
                f'</div>',
                unsafe_allow_html=True
            )

            st.button(
                "Load into Balancer",
                key=f"reload_hist_{idx}",
                on_click=load_history_entry,
                args=(entry,)
            )


# ==============================================================================
# VIEW 4: FAQs PAGE
# ==============================================================================
elif st.session_state.page == "faqs":
    st.markdown('<div class="card-eyebrow">FREQUENTLY ASKED QUESTIONS</div>', unsafe_allow_html=True)
    st.title("Frequently Asked Questions")
    st.caption("Simple answers about how NutriMath balances your meals and the math behind it.")

    with st.expander("1. Why does NutriMath strictly use 4 core ingredients (4×4 square system)?", expanded=True):
        st.markdown("""
NutriMath uses **Systems of Linear Equations**, **Gaussian Elimination**, and **Gauss-Jordan Elimination (Reduced Row Echelon Form or RREF)** implemented in `linear_algebra_solver.py`.

Because there are **four linear constraint equations** (**Core Ingredient Budget, Target Calories, Target Protein, and Total Serving Weight**), the system strictly requires **four unknown variables** ($x_1, x_2, x_3, x_4$) to form a **4×4 square coefficient matrix**:
- **Core Budget Equation:** $\\text{Price}_1 x_1 + \\text{Price}_2 x_2 + \\text{Price}_3 x_3 + \\text{Price}_4 x_4 = \\text{Total Budget} - \\text{Seasonings Cost}$
- **Calories Equation:** $\\text{Cal}_1 x_1 + \\text{Cal}_2 x_2 + \\text{Cal}_3 x_3 + \\text{Cal}_4 x_4 = \\text{Target Calories}$
- **Protein Equation:** $\\text{Prot}_1 x_1 + \\text{Prot}_2 x_2 + \\text{Prot}_3 x_3 + \\text{Prot}_4 x_4 = \\text{Target Protein}$
- **Total Weight Equation:** $100x_1 + 100x_2 + 100x_3 + 100x_4 = \\text{Target Serving Weight}$

Keeping the matrix strictly $4 \\times 4$ ensures a **unique exact solution** (one single gram measurement per ingredient) rather than infinitely many solutions with arbitrary free variables.
""")

    with st.expander("2. How do I balance a full Filipino dish like Sinigang or Pinakbet with only 4 slots?"):
        st.markdown("""
- **Seasonings & Broth Allowance:** Minor cooking essentials like tamarind mix, garlic, onion, soy sauce, vinegar, and cooking oil are accounted for under the **Seasonings / Broth (₱)** field so they are deducted from your total budget without adding extra matrix columns.
- **Grouped Veggie Mixes:** Use bundled options like **Sinigang Veggie Mix** or **Pinakbet Veggie Mix** as one of your four core variables alongside your main protein, secondary ingredient/root crop, and steamed rice.
""")

    with st.expander("3. What is the difference between Gaussian Elimination and Gauss-Jordan Elimination?"):
        st.markdown("""
- **Phase 1 — Gaussian Elimination (Forward Elimination):** Turns the main diagonal into `1`s and turns all numbers **below** the diagonal into `0`s (**Row Echelon Form / REF**).
- **Phase 2 — Gauss-Jordan Elimination (Backward Elimination):** Turns all numbers **above** the diagonal into `0`s as well (**Reduced Row Echelon Form / RREF**), giving the exact solution directly on the right-hand side.
""")

    with st.expander("4. What does a 'Negative Portion' warning mean?"):
        st.markdown("""
The RREF calculation is still mathematically accurate, but a negative value means your chosen targets cannot be realistically met with those four ingredients—for example, when the budget is too low for a very high protein or calorie goal. Increasing your budget or swapping an ingredient will give positive portions.
""")


# ==============================================================================
# VIEW 5: ABOUT US PAGE
# ==============================================================================
elif st.session_state.page == "about":
    st.markdown('<div class="card-eyebrow">PROJECT TEAM</div>', unsafe_allow_html=True)
    st.title("About Us")
    st.caption("Linear Algebra Project — Group 5")

    st.markdown(
        '<div class="clean-card">'
        '<h4 style="margin-top:0;">About NutriMath</h4>'
        '<p style="margin:0;">'
        'NutriMath is a web-based Pinoy Meal and Grocery Budget Balancer built in Python for <strong>MATH 018 (Long Examination 2)</strong>. '
        'It applies Systems of Linear Equations, Gaussian Elimination, and Gauss-Jordan Elimination (RREF) on a strict 4×4 square matrix to compute exact ingredient portions from user-defined budget and nutritional limits.'
        '</p></div>',
        unsafe_allow_html=True
    )

    st.markdown("### Group 5 Members")
    m_col1, m_col2 = st.columns(2, gap="medium")
    with m_col1:
        st.markdown(
            '<div class="clean-card"><div class="card-eyebrow">MEMBER 01</div><strong>Nadine Bagoyoro</strong><br><span>Developer</span></div>'
            '<div class="clean-card"><div class="card-eyebrow">MEMBER 02</div><strong>Aishee Nunez</strong><br><span>Planner</span></div>'
            '<div class="clean-card"><div class="card-eyebrow">MEMBER 03</div><strong>Ralph Padilla</strong><br><span>Planner</span></div>',
            unsafe_allow_html=True
        )
    with m_col2:
        st.markdown(
            '<div class="clean-card"><div class="card-eyebrow">MEMBER 04</div><strong>Rizza Capinpin</strong><br><span>Documentation</span></div>'
            '<div class="clean-card"><div class="card-eyebrow">MEMBER 05</div><strong>Kent Omandac</strong><br><span>Documentation</span></div>',
            unsafe_allow_html=True
        )