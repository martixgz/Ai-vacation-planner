import os
import base64
import streamlit as st
from PIL import Image
import io
from ai_engine import get_best_times, get_transport_options, get_activities, browse_travel_info

# Configure the browser tab layout
st.set_page_config(page_title="Tripology", layout="wide")

# =========================================================================
# DYNAMIC IMAGE PROCESSING
# =========================================================================
def get_base64_background(image_path):
    """Safely converts local background image into a base64 data-string."""
    possible_names = [image_path, "lanterns.jpg", "image_a06c5e.jpg", "marble.jpg"]
    for name in possible_names:
        if os.path.exists(name):
            with open(name, "rb") as img_file:
                encoded_bytes = base64.b64encode(img_file.read()).decode()
            return f"data:image/jpeg;base64,{encoded_bytes}"
    return ""

def get_transparent_logo_base64(image_path):
    """Loads the custom logo, strips the white background pixels, and returns base64."""
    if os.path.exists(image_path):
        img = Image.open(image_path).convert("RGBA")
        data = img.getdata()
        
        new_data = []
        for item in data:
            if item[0] > 240 and item[1] > 240 and item[2] > 240:
                new_data.append((255, 255, 255, 0))  # Transparent
            else:
                new_data.append(item)
                
        img.putdata(new_data)
        buffered = io.BytesIO()
        img.save(buffered, format="PNG")
        encoded_string = base64.b64encode(buffered.getvalue()).decode()
        return f"data:image/png;base64,{encoded_string}"
    return ""

# Generate visual asset strings
bg_data_string = get_base64_background("lanterns.jpg") 
logo_data_string = get_transparent_logo_base64("image_817be3.png")

# Initialize persistent session tracking keys
if "visited" not in st.session_state:
    st.session_state.visited = False
if "page" not in st.session_state:
    st.session_state.page = "step1_input"
if "destination" not in st.session_state:
    st.session_state.destination = ""
if "hotel_area" not in st.session_state:
    st.session_state.hotel_area = ""
if "transport_mode" not in st.session_state:
    st.session_state.transport_mode = "Flights"
if "activities_specifics" not in st.session_state:
    st.session_state.activities_specifics = ""

def dismiss_splash():
    st.session_state.visited = True

# =========================================================================
# CALLBACK FUNCTION FOR STEP 1 ENTER/BUTTON SUBMISSION
# =========================================================================
def handle_step1_submission():
    destination_value = st.session_state.get("step1_dest_widget", "").strip()
    
    if destination_value:
        st.session_state.destination = destination_value
        with st.spinner(f"AI Agent is checking current forecasts for {destination_value}..."):
            st.session_state["p1_data"] = get_best_times(destination_value)
            st.session_state.page = "step1_results"
    else:
        st.error("Please enter a destination first.")

# =========================================================================
# GLOBAL APPLICATION ENGINE CSS RULES
# =========================================================================
st.markdown(
    f"""
    <style>
    /* Global App Background */
    .stApp {{
        background-image: url("{bg_data_string}");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }}
    
    /* HYPER-TRANSLUCENT GLASS CARDS */
    .text-glass-card {{
        background: rgba(255, 255, 255, 0.08) !important; 
        backdrop-filter: blur(20px) saturate(150%) !important;
        -webkit-backdrop-filter: blur(20px) saturate(150%) !important;
        padding: 22px 32px !important;
        border-radius: 14px !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        margin-bottom: 18px !important;
        display: block;
    }}

    /* Translucent Input Bar */
    div[data-testid="stTextInputRootElement"] {{
        background-color: rgba(255, 255, 255, 0.1) !important;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        backdrop-filter: blur(10px);
    }}
    
    .stTextInput input {{
        color: #FFFFFF !important;
    }}

    /* Dull Red Buttons */
    div.stButton > button {{
        background-color: #8B0000 !important;
        color: #FFFFFF !important;
        border: none !important;
        font-weight: 600 !important;
        padding: 10px 28px !important;
        border-radius: 8px !important;
        transition: 0.3s;
    }}
    div.stButton > button:hover {{
        background-color: #A52A2A !important;
    }}

    /* Text styling */
    .text-glass-card h1, .text-glass-card h2, .text-glass-card h3 {{
        color: #ffffff !important;
        text-shadow: 0px 2px 8px rgba(0, 0, 0, 0.5);
    }}
    </style>
    """,
    unsafe_allow_html=True
)

# =========================================================================
# CONDITIONAL STATE ROUTER (SPLASH VS MAIN APPLICATION ENGINE)
# =========================================================================
if not st.session_state.visited:
    st.markdown("<br>", unsafe_allow_html=True) 
    st.markdown(
f"""
<div class="splash-box">
    <div style="display: flex; flex-direction: column; align-items: center; gap: 20px; margin-bottom: 25px; width: 100%;">
        <img style="height: 90px; width: auto;" src="{logo_data_string}">
        <div class="leafy-text-container">
            <span class="splash-title-text">Tripology</span>
        </div>
    </div>
    <p style="text-align: center; font-size: 16.5px; color: #FFFFFF; text-shadow: 0 2px 6px rgba(0,0,0,0.9); margin-bottom: 5px; font-family: 'Segoe UI', sans-serif; font-weight: 600;">
        Experience intuitive, automated AI itinerary engineering.
    </p>
</div>
""",
        unsafe_allow_html=True
    )
    
    _, inner_col, _ = st.columns([1.5, 1, 1.5])
    with inner_col:
        st.button("Enter Dashboard →", on_click=dismiss_splash, use_container_width=True)

else:
    # ==========================================================
    # STAGE 1 INPUT: Enter Destination
    # ==========================================================
    if st.session_state.page == "step1_input":
        st.markdown('<div class="text-glass-card"><h1>Customize your Trip</h1></div>', unsafe_allow_html=True)
        st.markdown('<div class="text-glass-card"><p>Plan your custom individual or group trip using live AI web crawling.</p></div>', unsafe_allow_html=True)
        st.markdown('<div class="text-glass-card"><h3>Step 1: Where do you want to go?</h3></div>', unsafe_allow_html=True)
        
        st.text_input(
            "Enter destination city or country:", 
            value=st.session_state.destination,
            key="step1_dest_widget",
            on_change=handle_step1_submission
        )
        st.button("Browse Live Best Timings & Events", on_click=handle_step1_submission)

    # ==========================================================
    # STAGE 1 RESULTS: Weather & Festivals View
    # ==========================================================
    elif st.session_state.page == "step1_results":
        st.markdown(f'<div class="text-glass-card"><h2>☀️ Dynamic Weather & Festival Analysis for {st.session_state.destination}</h2></div>', unsafe_allow_html=True)
        
        if "p1_data" in st.session_state:
            st.info(st.session_state["p1_data"])
        
        st.markdown("<br>", unsafe_allow_html=True)
        col1, col2, col3 = st.columns([2, 3, 2])
        with col1:
            if st.button("← Back to Input"):
                st.session_state.page = "step1_input"
                st.rerun()
        with col3:
            if st.button("Proceed to Transport →"):
                st.session_state.page = "step2_input"
                st.rerun()

    # ==========================================================
    # STAGE 2 INPUT: Transport Configuration
    # ==========================================================
    elif st.session_state.page == "step2_input":
        st.markdown(f'<div class="text-glass-card"><h2>Step 2: Transport Logistics to {st.session_state.destination}</h2></div>', unsafe_allow_html=True)
        
        mode = st.radio(
            "Select preferred mode of transport:", 
            ["Flights", "Trains", "Buses"], 
            index=["Flights", "Trains", "Buses"].index(st.session_state.transport_mode)
        )
        
        if st.button(f"Find Best {mode}"):
            st.session_state.transport_mode = mode
            with st.spinner(f"Searching web routes for {mode}..."):
                st.session_state["p2_data"] = get_transport_options(st.session_state.destination, mode)
                st.session_state.page = "step2_results"
                st.rerun()

    # ==========================================================
    # STAGE 2 RESULTS
    # ==========================================================
    elif st.session_state.page == "step2_results":
        st.markdown(f'<div class="text-glass-card"><h2>Step 2: Transport Logistics to {st.session_state.destination}</h2></div>', unsafe_allow_html=True)
        st.markdown(f'<div class="text-glass-card"><h3>🎫 {st.session_state.transport_mode} Options</h3></div>', unsafe_allow_html=True)
        
        if "p2_data" in st.session_state:
            st.write(st.session_state["p2_data"])
            
        st.markdown("<br>", unsafe_allow_html=True)
        col1, col2, col3 = st.columns([2, 3, 2])
        with col1:
            if st.button("← Back"):
                st.session_state.page = "step2_input"
                st.rerun()
        with col3:
            if st.button("Proceed to Activities →"):
                st.session_state.page = "step3_input"
                st.rerun()

    # ==========================================================
    # STAGE 3 INPUT: Local Area Setup
    # ==========================================================
    elif st.session_state.page == "step3_input":
        st.markdown(f'<div class="text-glass-card"><h2>Step 3: Localized Activities in {st.session_state.destination}</h2></div>', unsafe_allow_html=True)
        
        hotel = st.text_input("What neighborhood or hotel are you staying at?", st.session_state.hotel_area)
        specifics = st.text_input("Any particular requests? (e.g. kid-friendly, diving)", st.session_state.activities_specifics)
        
        if st.button("Scan Local Area"):
            if hotel:
                st.session_state.hotel_area = hotel
                st.session_state.activities_specifics = specifics
                combined_query = f"{hotel}. Asks: {specifics}" if specifics else hotel
                with st.spinner("Scouring nearby activities..."):
                    st.session_state["p3_data"] = get_activities(st.session_state.destination, combined_query)
                    st.session_state.page = "step3_results"
                    st.rerun()
            else:
                st.error("Accommodation area is required.")

    # ==========================================================
    # STAGE 3 RESULTS
    # ==========================================================
    elif st.session_state.page == "step3_results":
        st.markdown(f'<div class="text-glass-card"><h2>Step 3: Localized Activities in {st.session_state.destination}</h2></div>', unsafe_allow_html=True)
        st.markdown(f'<div class="text-glass-card"><h3>🎯 POIs near {st.session_state.hotel_area}</h3></div>', unsafe_allow_html=True)
        
        if "p3_data" in st.session_state:
            st.write(st.session_state["p3_data"])
            
        st.markdown("<br>", unsafe_allow_html=True)
        col1, col2, col3 = st.columns([2, 3, 2])
        with col1:
            if st.button("← Back"):
                st.session_state.page = "step3_input"
                st.rerun()
        with col3:
            if st.button("Calculate Budget →"):
                st.session_state.page = "step4_input"
                st.rerun()

    # ==========================================================
    # STAGE 4 INPUT
    # ==========================================================
    elif st.session_state.page == "step4_input":
        st.markdown('<div class="text-glass-card"><h2>Step 4: Cost & Trip Overview</h2></div>', unsafe_allow_html=True)
        st.markdown(f'<div class="text-glass-card"><p><b>Destination:</b> {st.session_state.destination}</p></div>', unsafe_allow_html=True)
        st.markdown(f'<div class="text-glass-card"><p><b>Transit:</b> {st.session_state.transport_mode}</p></div>', unsafe_allow_html=True)
        
        if st.button("Generate Final Financial Estimate"):
            calculation_prompt = f"Pricing summary for travel to {st.session_state.destination} via {st.session_state.transport_mode}."
            with st.spinner("Compiling global rates..."):
                st.session_state["p4_data"] = browse_travel_info(calculation_prompt)
                st.session_state.page = "step4_results"
                st.rerun()

    # ==========================================================
    # STAGE 4 RESULTS
    # ==========================================================
    elif st.session_state.page == "step4_results":
        st.markdown('<div class="text-glass-card"><h2>Step 4: Cost & Trip Overview</h2></div>', unsafe_allow_html=True)
        st.markdown('<div class="text-glass-card"><h3>💰 Budget Projections</h3></div>', unsafe_allow_html=True)
        
        if "p4_data" in st.session_state:
            st.success(st.session_state["p4_data"])
            
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🔄 Plan a New Trip"):
            st.session_state.clear()
            st.rerun()