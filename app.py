import streamlit as st
import requests
import time
import pandas as pd
import os
import re
import io
import sys
from agent_brain import NeuroSiri

# --- SAFE IMPORT FOR VOICE ---
# This prevents the app from crashing if libraries are missing
try:
    import sounddevice as sd
    import numpy as np
    from scipy.io.wavfile import write as write_wav
    import speech_recognition as sr
    import pyttsx3
    import json
    voice_enabled = True
except ImportError:
    voice_enabled = False
    pyttsx3 = None
    print("⚠️ Voice libraries not installed. Run: pip install sounddevice scipy SpeechRecognition pyttsx3")

# --- CONFIGURATION ---
# ... (Rest of your code stays the same) ...

# --- CONFIGURATION ---
PRODUCT_SERVICE_URL = os.getenv("PRODUCT_SERVICE_URL", "http://localhost:8001")
AUTH_SERVICE_URL = os.getenv("AUTH_SERVICE_URL", "http://localhost:8002")
ORDER_SERVICE_URL = os.getenv("ORDER_SERVICE_URL", "http://localhost:8003")

st.set_page_config(
    page_title="NeuroKart | Intelligent Commerce Platform", 
    page_icon="🧠", 
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    /* === GLOBAL THEME === */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    
    * {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    .stApp {
        background: #ffffff;
    }
    
    /* === MAIN CONTENT AREA === */
    .main {
        background: #ffffff;
        padding: 2rem;
    }
    
    /* === SIDEBAR STYLING === */
    [data-testid="stSidebar"] {
        background: #f8f9fa;
        border-right: 1px solid #dee2e6;
    }
    
    [data-testid="stSidebar"] * {
        color: #212529 !important;
    }
    
    [data-testid="stSidebar"] .stButton button {
        background: #212529;
        color: white !important;
        border: none;
        border-radius: 6px;
        padding: 0.75rem 1.5rem;
        font-weight: 600;
        transition: all 0.2s ease;
    }
    
    [data-testid="stSidebar"] .stButton button:hover {
        background: #000000;
    }
    
    /* === HEADERS === */
    h1 {
        color: #212529;
        font-weight: 700;
        font-size: 2.5rem !important;
        margin-bottom: 1rem;
    }
    
    h2 {
        color: #212529;
        font-weight: 600;
        font-size: 1.75rem !important;
        margin: 1.5rem 0 1rem 0;
    }
    
    h3 {
        color: #212529;
        font-weight: 600;
        font-size: 1.25rem !important;
    }
    
    /* === TABS === */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: #f8f9fa;
        padding: 8px;
        border-radius: 8px;
    }
    
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        background: transparent;
        border-radius: 6px;
        color: #6c757d;
        font-weight: 600;
        padding: 0 24px;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        background: #e9ecef;
        color: #212529;
    }
    
    .stTabs [aria-selected="true"] {
        background: #212529 !important;
        color: white !important;
    }
    
    /* === BUTTONS === */
    .stButton button {
        background: #212529;
        color: white;
        border: none;
        border-radius: 6px;
        padding: 0.75rem 2rem;
        font-weight: 600;
        font-size: 1rem;
        transition: all 0.2s ease;
    }
    
    .stButton button:hover {
        background: #000000;
    }
    
    /* === INPUT FIELDS === */
    .stTextInput input, .stTextArea textarea, .stNumberInput input {
        border: 2px solid #dee2e6;
        border-radius: 6px;
        padding: 0.875rem 1rem;
        font-size: 1rem;
        transition: all 0.2s ease;
        background: white;
    }
    
    .stTextInput input:focus, .stTextArea textarea:focus, .stNumberInput input:focus {
        border-color: #212529;
        outline: none;
        box-shadow: 0 0 0 3px rgba(33, 37, 41, 0.1);
    }
    
    /* === PRODUCT CARDS === */
    .product-card {
        background: white;
        padding: 2rem;
        border-radius: 8px;
        border: 2px solid #dee2e6;
        transition: all 0.3s ease;
        margin: 1.5rem 0;
    }
    
    .product-card:hover {
        border-color: #212529;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
    }
    
    /* === CHAT MESSAGES === */
    .user-msg {
        background: #212529;
        color: white;
        padding: 1rem 1.5rem;
        border-radius: 8px 8px 2px 8px;
        margin: 0.75rem 0;
        margin-left: 20%;
        font-weight: 500;
    }
    
    .bot-msg {
        background: #f8f9fa;
        color: #212529;
        padding: 1rem 1.5rem;
        border-radius: 8px 8px 8px 2px;
        margin: 0.75rem 0;
        margin-right: 20%;
        border: 1px solid #dee2e6;
        font-weight: 500;
    }
    
    /* === SUCCESS/ERROR MESSAGES === */
    .stSuccess {
        background: #d1e7dd;
        color: #0f5132;
        border: 1px solid #badbcc;
        border-radius: 6px;
        padding: 1rem;
    }
    
    .stError {
        background: #f8d7da;
        color: #842029;
        border: 1px solid #f5c2c7;
        border-radius: 6px;
        padding: 1rem;
    }
    
    .stWarning {
        background: #fff3cd;
        color: #664d03;
        border: 1px solid #ffecb5;
        border-radius: 6px;
        padding: 1rem;
    }
    
    .stInfo {
        background: #cff4fc;
        color: #055160;
        border: 1px solid #b6effb;
        border-radius: 6px;
        padding: 1rem;
    }
    
    /* === DATAFRAME STYLING === */
    .stDataFrame {
        border-radius: 6px;
        overflow: hidden;
        border: 1px solid #dee2e6;
    }
    
    /* === DIVIDERS === */
    hr {
        margin: 2rem 0;
        border: none;
        height: 1px;
        background: #dee2e6;
    }
    
    /* === SELECTBOX === */
    .stSelectbox > div > div {
        border-radius: 6px;
        border: 2px solid #dee2e6;
    }
    
    /* === POPOVER === */
    [data-testid="stPopover"] {
        background: white;
        border-radius: 8px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
        border: 1px solid #dee2e6;
    }
    
    /* === BADGE === */
    .badge {
        display: inline-block;
        padding: 0.5rem 1rem;
        border-radius: 4px;
        background: #212529;
        color: white;
        font-weight: 600;
        font-size: 0.875rem;
    }
</style>
""", unsafe_allow_html=True)

if "token" not in st.session_state: st.session_state["token"] = None
if "username" not in st.session_state: st.session_state["username"] = None
if "negotiated_deals" not in st.session_state: st.session_state["negotiated_deals"] = {}
if "chat_history" not in st.session_state: st.session_state["chat_history"] = []

# Initialize NeuroSiri Agent
if "neurosiri" not in st.session_state:
    st.session_state["neurosiri"] = NeuroSiri(
        product_service_url=PRODUCT_SERVICE_URL,
        order_service_url=ORDER_SERVICE_URL
    )

# Update agent credentials when user logs in
if st.session_state["token"] and st.session_state["username"]:
    st.session_state["neurosiri"].update_credentials(
        auth_token=st.session_state["token"],
        username=st.session_state["username"]
    )

# --- VOICE HELPER FUNCTIONS ---
def record_audio_streamlit(duration=5, sample_rate=44100):
    """Records audio using sounddevice (same as voice_mic.py)"""
    try:
        recording = sd.rec(int(duration * sample_rate), 
                          samplerate=sample_rate, 
                          channels=1, 
                          dtype='int16')
        sd.wait()
        
        # Check audio level
        audio_level = np.abs(recording).mean()
        print(f"🎤 Recording complete (Level: {audio_level:.2f})")
        
        return recording, sample_rate, audio_level
    except Exception as e:
        print(f"❌ Recording error: {e}")
        return None, None, 0

def speech_to_text(audio_data, sample_rate):
    """Converts recorded audio to text using Google Speech Recognition (same as voice_mic.py)"""
    try:
        # Save to temp file
        temp_file = "temp_streamlit_audio.wav"
        write_wav(temp_file, sample_rate, audio_data)
        
        # Use speech recognition
        recognizer = sr.Recognizer()
        recognizer.energy_threshold = 300
        recognizer.dynamic_energy_threshold = True
        recognizer.pause_threshold = 0.8
        
        with sr.AudioFile(temp_file) as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio = recognizer.record(source)
            
            # Try to recognize
            try:
                text = recognizer.recognize_google(audio, language='en-US', show_all=False)
                print(f"✅ Recognized: '{text}'")
            except sr.UnknownValueError:
                # Try without language specification
                text = recognizer.recognize_google(audio)
                print(f"✅ Recognized (retry): '{text}'")
        
        # Cleanup
        if os.path.exists(temp_file):
            os.remove(temp_file)
        
        return text
        
    except sr.UnknownValueError:
        print("❌ Could not understand audio")
        return None
    except sr.RequestError as e:
        print(f"❌ Speech API error: {e}")
        return None
    except json.JSONDecodeError:
        print("❌ API returned invalid response")
        return None
    except Exception as e:
        print(f"❌ Recognition error: {e}")
        return None

def text_to_speech(text):
    """Converts text to speech and plays it (same efficient approach as voice_mic.py)"""
    try:
        engine = pyttsx3.init()
        engine.setProperty('rate', 180)
        
        # For long text, break into sentences
        if len(text) > 300:
            sentences = text.replace('! ', '!|').replace('. ', '.|').replace('? ', '?|').split('|')
            for sentence in sentences:
                if sentence.strip():
                    engine.say(sentence.strip())
                    engine.runAndWait()
        else:
            engine.say(text)
            engine.runAndWait()
        
        engine.stop()
        del engine
        print("✅ TTS completed")
        return True
    except Exception as e:
        print(f"❌ TTS Error: {e}")
        return False

def process_voice_command(user_query):
    """
    Routes voice commands through the NeuroSiri autonomous agent.
    The agent handles intent recognition and executes real backend tasks.
    """
    try:
        # Get agent from session state
        agent = st.session_state.get("neurosiri")
        if not agent:
            return "Agent not initialized. Please refresh the page."
        
        # Process command through the agent
        response = agent.process_command(user_query)
        print(f"✅ Response: {response[:100]}..." if len(response) > 100 else f"✅ Response: {response}")
        
        return response
        
    except Exception as e:
        print(f"❌ Processing error: {e}")
        return "I encountered an error processing your command. Please try again."

# --- SIDEBAR: PREMIUM AUTH UI ---
with st.sidebar:
    st.markdown("""
        <div style='text-align: center; padding: 2rem 0 1rem 0;'>
            <h1 style='font-size: 2.5rem; margin-bottom: 0.5rem; color: #212529;'>🧠</h1>
            <h2 style='font-size: 1.5rem; font-weight: 700; margin: 0; color: #212529;'>NeuroKart</h2>
            <p style='color: #6c757d; margin-top: 0.5rem; font-size: 0.875rem;'>Intelligent Commerce Platform</p>
        </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<hr style='border-color: #dee2e6; margin: 1.5rem 0;'>", unsafe_allow_html=True)
    
    if st.session_state["token"] is None:
        auth_mode = st.radio("", ["Login", "Sign Up"], horizontal=True, label_visibility="collapsed")
        
        if auth_mode == "Login":
            st.markdown("<h3 style='color: #212529; text-align: center; margin-bottom: 1.5rem;'>Welcome Back</h3>", unsafe_allow_html=True)
            with st.form("login", clear_on_submit=False):
                user = st.text_input("Username", placeholder="Enter your username")
                pw = st.text_input("Password", type="password", placeholder="Enter your password")
                
                col1, col2, col3 = st.columns([1, 2, 1])
                with col2:
                    submit = st.form_submit_button("🚀 Login", use_container_width=True)
                
                if submit:
                    try:
                        resp = requests.post(f"{AUTH_SERVICE_URL}/login", json={"username": user, "password": pw})
                        if resp.status_code == 200:
                            st.session_state["token"] = resp.json()["access_token"]
                            st.session_state["username"] = user
                            st.success("✅ Login successful!")
                            time.sleep(1)
                            st.rerun()
                        else: 
                            st.error("❌ Invalid credentials")
                    except: 
                        st.error("⚠️ Authentication service offline")
        else:
            st.markdown("<h3 style='color: #212529; text-align: center; margin-bottom: 1.5rem;'>Create Account</h3>", unsafe_allow_html=True)
            with st.form("signup", clear_on_submit=True):
                user = st.text_input("Username", placeholder="Choose a username")
                pw = st.text_input("Password", type="password", placeholder="Create a password")
                
                col1, col2, col3 = st.columns([1, 2, 1])
                with col2:
                    submit = st.form_submit_button("✨ Sign Up", use_container_width=True)
                
                if submit:
                    try:
                        resp = requests.post(f"{AUTH_SERVICE_URL}/signup", json={"username": user, "password": pw})
                        if resp.status_code == 200:
                            st.success("✅ Account created! Please login.")
                        else:
                            st.error("❌ Username already exists")
                    except:
                        st.error("⚠️ Service unavailable")
    else:
        st.markdown(f"""
            <div style='background: #f8f9fa; padding: 1.5rem; border-radius: 8px; text-align: center; margin: 1rem 0; border: 2px solid #dee2e6;'>
                <div style='font-size: 3rem; margin-bottom: 0.5rem;'>👤</div>
                <h3 style='color: #212529; margin: 0.5rem 0;'>{st.session_state['username']}</h3>
                <span class='badge'>Premium Member</span>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.clear()
            st.rerun()
        
        st.markdown("<hr style='border-color: rgba(255,255,255,0.1); margin: 1.5rem 0;'>", unsafe_allow_html=True)
        
        # Quick Actions
        st.markdown("""
            <div style='padding: 1rem;'>
                <p style='color: #94a3b8; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 1rem;'>Quick Access</p>
            </div>
        """, unsafe_allow_html=True)
        
        if st.button("📦 View My Orders", use_container_width=True, key="sidebar_orders"):
            st.session_state["active_tab"] = "orders"
            st.rerun()
        
        active_deals = len(st.session_state.get("negotiated_deals", {}))
        if active_deals > 0:
            st.markdown(f"""
                <div style='background: rgba(16, 185, 129, 0.2); padding: 1rem; border-radius: 12px; margin-top: 1rem; text-align: center;'>
                    <p style='color: #10b981; font-weight: 600; margin: 0;'>💎 {active_deals} Active Deal{'s' if active_deals != 1 else ''}</p>
                </div>
            """, unsafe_allow_html=True)

# --- MAIN APP ---
st.markdown("""
    <div style='text-align: center; margin-bottom: 2rem;'>
        <h1 style='font-size: 3.5rem; margin-bottom: 0.5rem;'>Intelligent Inventory System</h1>
        <p style='font-size: 1.25rem; color: #64748b; font-weight: 500;'>Powered by AI • Real-time Search • Smart Negotiations</p>
    </div>
""", unsafe_allow_html=True)

# ENHANCED TABS WITH ICONS
tab_search, tab_agent, tab_voice, tab_orders = st.tabs([
    "🔍 Product Search", 
    "🤖 AI Consultant", 
    "🎙️ Voice Assistant", 
    "📦 My Orders"
])

# 1. ENHANCED SEARCH TAB
with tab_search:
    st.markdown("### 🔎 Search Products")
    
    col1, col2 = st.columns([4, 1])
    with col1:
        query = st.text_input("Search Products", placeholder="Search for products, brands, categories...", label_visibility="collapsed", key="search_input")
    with col2:
        search_btn = st.button("🔍 Search", type="primary", use_container_width=True)
    
    if query or search_btn:
        try:
            with st.spinner("🔄 Searching inventory..."):
                resp = requests.get(f"{PRODUCT_SERVICE_URL}/search", params={"q": query})
                products = resp.json() if resp.status_code == 200 else []
            
            if products:
                st.markdown(f"<p style='color: #1e293b; font-weight: 600; margin: 1.5rem 0; font-size: 1.1rem;'>✨ Found <strong>{len(products)}</strong> products</p>", unsafe_allow_html=True)
                
                for p in products:
                    st.markdown('<div class="product-card">', unsafe_allow_html=True)
                    
                    col_info, col_actions = st.columns([2, 1])
                    
                    with col_info:
                        st.markdown(f"<h3 style='color: #1e293b; margin-bottom: 1rem;'>{p['name']}</h3>", unsafe_allow_html=True)
                        st.markdown(f"<p style='color: #64748b; line-height: 1.6; margin-bottom: 1rem;'>{p['description']}</p>", unsafe_allow_html=True)
                        st.markdown(f"<h2 style='color: #667eea; margin: 0;'>${p['price']}</h2>", unsafe_allow_html=True)
                    
                    with col_actions:
                        st.markdown("<div style='margin-top: 1rem;'>", unsafe_allow_html=True)
                        
                        # Buy Button
                        if st.button("🛒 Buy Now", key=f"b_{p['id']}", type="primary", use_container_width=True): 
                            if st.session_state["token"]:
                                try:
                                    requests.post(f"{ORDER_SERVICE_URL}/order", 
                                        json={"product_id": p['id'], "quantity": 1},
                                        headers={"Authorization": f"Bearer {st.session_state['token']}"}, 
                                        timeout=5)
                                    st.balloons()
                                    st.success("✅ Order placed successfully!")
                                    st.info("💡 Go to 'My Orders' tab and click Refresh in 3-5 seconds")
                                    # Clear both cache keys
                                    for key in ["orders_cache", "orders_timestamp"]:
                                        if key in st.session_state:
                                            del st.session_state[key]
                                except Exception as e:
                                    st.error(f"⚠️ Order failed: {e}")
                            else: 
                                st.warning("⚠️ Please login first")
                        
                        # Negotiate Button
                        if p['name'] in st.session_state["negotiated_deals"]:
                            deal_price = st.session_state["negotiated_deals"][p['name']]
                            if st.button(f"💎 Buy @ ${deal_price}", key=f"cl_{p['id']}", use_container_width=True):
                                if st.session_state["token"]:
                                    try:
                                        requests.post(f"{ORDER_SERVICE_URL}/order", 
                                            json={"product_id": p['id'], "quantity": 1, "negotiated_price": float(deal_price)},
                                            headers={"Authorization": f"Bearer {st.session_state['token']}"},
                                            timeout=5)
                                        st.balloons()
                                        st.success(f"🎉 Order placed at ${deal_price}!")
                                        st.info("💡 Go to 'My Orders' tab and click Refresh in 3-5 seconds")
                                        # Remove the deal after claiming
                                        del st.session_state["negotiated_deals"][p['name']]
                                        # Clear both cache keys
                                        for key in ["orders_cache", "orders_timestamp"]:
                                            if key in st.session_state:
                                                del st.session_state[key]
                                    except Exception as e:
                                        st.error(f"⚠️ Order failed: {e}")
                                else:
                                    st.warning("⚠️ Please login first")
                        else:
                            with st.popover("💰 Negotiate Price", use_container_width=True):
                                st.markdown("### Make Your Offer")
                                off = st.number_input("Your Offer ($)", value=float(p['price']) * 0.85, key=f"o_{p['id']}", step=0.01)
                                if st.button("📨 Submit Offer", key=f"sb_{p['id']}", type="primary"):
                                    res = requests.post(f"{PRODUCT_SERVICE_URL}/negotiate", 
                                        json={"product_id": p['id'], "product_name": p['name'], "current_price": p['price'], "user_offer": off})
                                    if res.json()["accepted"]:
                                        st.balloons()
                                        st.success("🎊 Offer accepted!")
                                        st.session_state["negotiated_deals"][p['name']] = off
                                        time.sleep(1)
                                        st.rerun()
                                    else: 
                                        st.error(f"❌ {res.json()['reply']}")

                        # Pitch Button
                        pitch_key = f"pitch_{p['id']}"
                        if pitch_key not in st.session_state:
                            st.session_state[pitch_key] = None
                        
                        if st.button("💡 Show Pitch", key=f"p_{p['id']}", use_container_width=True):
                            with st.spinner("✨ Generating AI pitch..."):
                                try:
                                    # Add timeout for faster response
                                    res = requests.post(
                                        f"{PRODUCT_SERVICE_URL}/products/{p['id']}/pitch", 
                                        json={"user_query": query},
                                        timeout=10  # 10 second timeout
                                    )
                                    
                                    if res.status_code == 200:
                                        pitch_text = res.json().get('pitch', 'No pitch available')
                                        st.session_state[pitch_key] = pitch_text
                                    else:
                                        st.session_state[pitch_key] = f"⚡ Quick Pitch: {p['name']} - {p['description']}"
                                        
                                except requests.Timeout:
                                    st.session_state[pitch_key] = f"⚡ {p['name']} is an excellent choice! {p['description']} Available now for ${p['price']}."
                                    st.warning("⚠️ AI pitch timed out - showing quick summary")
                                except Exception as e:
                                    st.session_state[pitch_key] = f"⚡ {p['name']}: {p['description']} - A great product at ${p['price']}!"
                                    st.warning(f"⚠️ Using fallback pitch")
                                
                                st.rerun()
                        
                        # Display pitch if available
                        if st.session_state[pitch_key]:
                            pitch_text = st.session_state[pitch_key]
                            st.markdown(f"""
                                <div style='background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%); 
                                            padding: 2.5rem; 
                                            border-radius: 20px; 
                                            border-left: 6px solid #667eea;
                                            margin: 1.5rem 0;
                                            box-shadow: 0 10px 30px rgba(0,0,0,0.1);'>
                                    <div style='display: flex; align-items: center; margin-bottom: 1.5rem;'>
                                        <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                                                    width: 60px; height: 60px; border-radius: 50%;
                                                    display: flex; align-items: center; justify-content: center;
                                                    font-size: 1.8rem; margin-right: 1rem; box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);'>
                                            🎯
                                        </div>
                                        <div>
                                            <h3 style='color: #1e293b; margin: 0; font-size: 1.5rem; font-weight: 700;'>AI Product Pitch</h3>
                                            <p style='color: #64748b; margin: 0.25rem 0 0 0; font-size: 0.9rem;'>Personalized recommendation for you</p>
                                        </div>
                                    </div>
                                    <div style='background: white; 
                                                padding: 2rem; 
                                                border-radius: 12px; 
                                                line-height: 1.8;
                                                color: #334155;
                                                font-size: 1.05rem;
                                                box-shadow: inset 0 2px 4px rgba(0,0,0,0.06);'>
                                        {pitch_text}
                                    </div>
                                    <div style='margin-top: 1.5rem; padding-top: 1.5rem; border-top: 2px solid #e2e8f0; text-align: center;'>
                                        <span style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                                                    -webkit-background-clip: text;
                                                    -webkit-text-fill-color: transparent;
                                                    font-weight: 700;
                                                    font-size: 0.9rem;
                                                    letter-spacing: 0.5px;'>
                                            ✨ POWERED BY NEUROKART AI ✨
                                        </span>
                                    </div>
                                </div>
                            """, unsafe_allow_html=True)
                            
                            # Clear pitch button
                            if st.button("✖️ Close Pitch", key=f"close_{p['id']}", use_container_width=True):
                                st.session_state[pitch_key] = None
                                st.rerun()
                        
                        st.markdown("</div>", unsafe_allow_html=True)
                    
                    st.markdown('</div>', unsafe_allow_html=True)
                    st.markdown("<br>", unsafe_allow_html=True)
            else:
                st.markdown("""
                    <div style='text-align: center; padding: 4rem 2rem; background: #f8fafc; border-radius: 16px; margin: 2rem 0;'>
                        <h2 style='color: #64748b; font-size: 2rem;'>🔍</h2>
                        <h3 style='color: #475569; margin-top: 1rem;'>No products found</h3>
                        <p style='color: #94a3b8;'>Try a different search term</p>
                    </div>
                """, unsafe_allow_html=True)
        except Exception as e:
            st.error(f"⚠️ Error: {e}")

# 2. ENHANCED AGENT TAB
with tab_agent:
    st.markdown("### 🤖 AI Shopping Consultant")
    st.markdown("<p style='color: #64748b; margin-bottom: 2rem;'>Get personalized product recommendations and expert advice</p>", unsafe_allow_html=True)
    
    col1, col2 = st.columns([5, 1])
    with col1:
        q = st.text_area("Ask AI Consultant", placeholder="Ask me anything... e.g., 'What's the best laptop under $1000?'", height=100, label_visibility="collapsed")
    with col2:
        ask_btn = st.button("💬 Ask", type="primary", use_container_width=True)
    
    if ask_btn and q:
        with st.spinner("🧠 AI is thinking..."):
            try:
                res = requests.post(f"{PRODUCT_SERVICE_URL}/ask", json={"question": q})
                answer = res.json()["answer"]
                
                st.markdown("""
                    <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 2rem; border-radius: 16px; margin: 1.5rem 0; color: white;'>
                        <h3 style='color: white !important; -webkit-text-fill-color: white !important; margin-bottom: 1rem;'>🤖 AI Response</h3>
                        <p style='line-height: 1.8; font-size: 1.1rem;'>{}</p>
                    </div>
                """.format(answer), unsafe_allow_html=True)
            except Exception as e:
                st.error(f"⚠️ Error: {e}")
    
    # Sample Questions
    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("### 💡 Try These Questions")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("🏃 Best running shoes", use_container_width=True):
            st.session_state["sample_q"] = "What are the best running shoes?"
    with col2:
        if st.button("💻 Laptop comparison", use_container_width=True):
            st.session_state["sample_q"] = "Compare laptops under $1000"
    with col3:
        if st.button("🎧 Headphone recommendations", use_container_width=True):
            st.session_state["sample_q"] = "Recommend good headphones"

# 3. PREMIUM VOICE ASSISTANT TAB
with tab_voice:
    st.markdown("""
        <div class='voice-container'>
            <h1 style='font-size: 4rem; margin-bottom: 0.5rem;'>🎙️</h1>
            <h2 style='color: white !important; -webkit-text-fill-color: white !important; font-size: 2.5rem;'>Voice Assistant</h2>
            <p style='color: rgba(255,255,255,0.9); font-size: 1.1rem; margin-top: 1rem;'>Talk to NeuroKart naturally - Ask questions, search products, and place orders</p>
        </div>
    """, unsafe_allow_html=True)
    
    # TEXT INTERFACE (Always available)
    st.markdown("### 💬 Text Chat")
    col1, col2 = st.columns([5, 1])
    with col1:
        text_input = st.text_input("Text Command", placeholder="Type your command... e.g., 'Find Nike shoes', 'Explain Dyson V15'", label_visibility="collapsed", key="text_cmd")
    with col2:
        send_btn = st.button("📤 Send", type="primary", use_container_width=True)
    
    if send_btn and text_input:
        st.session_state.chat_history.append({"role": "user", "text": text_input})
        with st.spinner("🧠 Processing your request..."):
            bot_reply = process_voice_command(text_input)
        st.session_state.chat_history.append({"role": "bot", "text": bot_reply})
        st.rerun()
    
    st.markdown("<hr>", unsafe_allow_html=True)
    
    if voice_enabled:
        st.markdown("### 🎤 Voice Recording")
        st.markdown("<p style='color: #64748b; margin-bottom: 1.5rem;'>Click the button below and speak clearly into your microphone</p>", unsafe_allow_html=True)
        
        # Centered recording controls
        col_left, col_center, col_right = st.columns([1, 2, 1])
        
        with col_center:
            # Duration selector
            duration = st.selectbox("⏱️ Recording Duration", [3, 5, 7, 10], index=1, key="duration")
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            # Large speak button
            if st.button("🎙️ START RECORDING", type="primary", use_container_width=True, key="speak_btn"):
                print(f"\n{'='*80}")
                print(f"VOICE RECORDING STARTED - Duration: {duration}s")
                print(f"{'='*80}\n")
                
                # Recording feedback
                status_placeholder = st.empty()
                status_placeholder.markdown("""
                    <div style='background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%); padding: 2rem; border-radius: 16px; text-align: center; animation: pulse 1.5s infinite;'>
                        <h2 style='color: white !important; -webkit-text-fill-color: white !important; margin: 0;'>🔴 RECORDING NOW</h2>
                        <p style='color: white; margin-top: 0.5rem; font-size: 1.2rem;'>Speak clearly into your microphone...</p>
                    </div>
                    <style>
                        @keyframes pulse {
                            0%, 100% { opacity: 1; }
                            50% { opacity: 0.8; }
                        }
                    </style>
                """, unsafe_allow_html=True)
                
                audio_data, sample_rate, audio_level = record_audio_streamlit(duration=duration)
                
                status_placeholder.success(f"✅ Recording Complete! (Level: {audio_level:.2f})")
                print(f"✅ Recording finished - Audio level: {audio_level:.2f}")
                
                if audio_data is not None and audio_level >= 10:
                    # Speech recognition
                    status_placeholder.info("🔄 Converting speech to text...")
                    user_text = speech_to_text(audio_data, sample_rate)
                    
                    if user_text:
                        status_placeholder.empty()
                        st.balloons()
                        
                        st.markdown("""
                            <div style='background: #10b981; padding: 1.5rem; border-radius: 16px; text-align: center; margin: 1.5rem 0;'>
                                <h3 style='color: white !important; -webkit-text-fill-color: white !important; margin: 0;'>✅ Voice Captured Successfully!</h3>
                            </div>
                        """, unsafe_allow_html=True)
                        
                        st.markdown(f"""
                            <div style='background: #f8fafc; padding: 2rem; border-radius: 16px; border: 2px solid #e2e8f0; margin: 1rem 0;'>
                                <p style='color: #64748b; font-size: 0.875rem; margin-bottom: 0.5rem;'>YOU SAID:</p>
                                <h2 style='color: #1e293b; margin: 0;'>"{user_text}"</h2>
                            </div>
                        """, unsafe_allow_html=True)
                        
                        st.session_state.chat_history.append({"role": "user", "text": user_text})
                        
                        # Process with agent
                        st.markdown("<hr>", unsafe_allow_html=True)
                        with st.spinner("🧠 NeuroSiri is processing your request..."):
                            bot_reply = process_voice_command(user_text)
                        
                        st.markdown(f"""
                            <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 2rem; border-radius: 16px; margin: 1rem 0; color: white;'>
                                <h3 style='color: white !important; -webkit-text-fill-color: white !important; margin-bottom: 1rem;'>🤖 NeuroSiri Response</h3>
                                <p style='font-size: 1.1rem; line-height: 1.8;'>{bot_reply}</p>
                            </div>
                        """, unsafe_allow_html=True)
                        
                        st.session_state.chat_history.append({"role": "bot", "text": bot_reply})
                        
                        # Speak response
                        with st.spinner("🔊 Playing audio response..."):
                            text_to_speech(bot_reply)
                        
                        st.rerun()
                    else:
                        status_placeholder.error("❌ Could not understand. Please try again.")
                elif audio_data is not None and audio_level < 10:
                    status_placeholder.warning("⚠️ Audio too quiet! Please speak louder.")
                else:
                    status_placeholder.error("❌ Recording failed. Please try again.")
            
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown("""
                <div style='background: #f8fafc; padding: 1rem; border-radius: 12px; text-align: center;'>
                    <p style='color: #64748b; font-size: 0.875rem; margin: 0;'>💡 <strong>Tip:</strong> Speak clearly and minimize background noise</p>
                </div>
            """, unsafe_allow_html=True)
        
        st.markdown("<hr style='margin: 3rem 0;'>", unsafe_allow_html=True)
        
        # Conversation History
        st.markdown("### 💬 Conversation History")
        if st.session_state.chat_history:
            for chat in reversed(st.session_state.chat_history[-10:]):
                if chat["role"] == "user":
                    st.markdown(f"<div class='user-msg'>👤 {chat['text']}</div>", unsafe_allow_html=True)
                else:
                    st.markdown(f"<div class='bot-msg'>🤖 {chat['text']}</div>", unsafe_allow_html=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("🗑️ Clear History", use_container_width=True):
                st.session_state.chat_history = []
                st.rerun()
        else:
            st.markdown("""
                <div style='text-align: center; padding: 3rem 2rem; background: #f8fafc; border-radius: 16px;'>
                    <h3 style='color: #64748b;'>💬</h3>
                    <p style='color: #94a3b8;'>No conversation yet. Start by typing or recording!</p>
                </div>
            """, unsafe_allow_html=True)
                
    else:
        st.markdown("""
            <div style='background: #fef2f2; padding: 2rem; border-radius: 16px; border: 2px solid #fecaca; text-align: center;'>
                <h3 style='color: #dc2626;'>⚠️ Voice Libraries Not Installed</h3>
                <p style='color: #991b1b; margin: 1rem 0;'>To use voice features, please install the required libraries:</p>
            </div>
        """, unsafe_allow_html=True)
        st.code("pip install sounddevice scipy SpeechRecognition pyttsx3", language="bash")
        st.info("💡 After installing, please restart the application.")

# 4. ENHANCED ORDERS TAB
with tab_orders:
    st.markdown("### 📦 Order History")
    st.markdown("<p style='color: #64748b; margin-bottom: 2rem;'>View and track all your orders</p>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 1, 4])
    with col1:
        if st.button("🔄 Refresh Orders", type="primary", use_container_width=True):
            # Clear cache to force refresh
            for key in ["orders_cache", "orders_timestamp"]:
                if key in st.session_state:
                    del st.session_state[key]
            st.rerun()
    
    with col2:
        # Show last refresh time if available
        if "orders_timestamp" in st.session_state:
            seconds_ago = int(time.time() - st.session_state["orders_timestamp"])
            st.caption(f"Updated {seconds_ago}s ago")
    
    if st.session_state["token"]:
        try:
            # Check cache first
            if "orders_cache" not in st.session_state or "orders_timestamp" not in st.session_state:
                fetch_orders = True
            else:
                # Refresh if cache is older than 5 seconds
                cache_age = time.time() - st.session_state["orders_timestamp"]
                fetch_orders = cache_age > 5
            
            if fetch_orders:
                with st.spinner("📦 Loading your orders..."):
                    res = requests.get(
                        f"{ORDER_SERVICE_URL}/orders/{st.session_state['username']}", 
                        headers={"Authorization": f"Bearer {st.session_state['token']}"}
                    )
                    # Cache the response
                    st.session_state["orders_cache"] = res
                    st.session_state["orders_timestamp"] = time.time()
            else:
                res = st.session_state["orders_cache"]
            
            if res.status_code == 200:
                orders = res.json()
                
                if orders:
                    df = pd.DataFrame(orders)
                    
                    # Display stats
                    order_count = len(orders)
                    st.success(f"✅ Loaded {order_count} order{'s' if order_count != 1 else ''}")
                    
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.markdown("""
                            <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 1.5rem; border-radius: 16px; text-align: center;'>
                                <h3 style='color: white !important; -webkit-text-fill-color: white !important; font-size: 2rem; margin: 0;'>{}</h3>
                                <p style='color: rgba(255,255,255,0.9); margin: 0.5rem 0 0 0;'>Total Orders</p>
                            </div>
                        """.format(order_count), unsafe_allow_html=True)
                    
                    with col2:
                        st.markdown("""
                            <div style='background: linear-gradient(135deg, #10b981 0%, #059669 100%); padding: 1.5rem; border-radius: 16px; text-align: center;'>
                                <h3 style='color: white !important; -webkit-text-fill-color: white !important; font-size: 2rem; margin: 0;'>✓</h3>
                                <p style='color: rgba(255,255,255,0.9); margin: 0.5rem 0 0 0;'>Delivered</p>
                            </div>
                        """, unsafe_allow_html=True)
                    
                    with col3:
                        st.markdown("""
                            <div style='background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%); padding: 1.5rem; border-radius: 16px; text-align: center;'>
                                <h3 style='color: white !important; -webkit-text-fill-color: white !important; font-size: 2rem; margin: 0;'>⏳</h3>
                                <p style='color: rgba(255,255,255,0.9); margin: 0.5rem 0 0 0;'>In Transit</p>
                            </div>
                        """, unsafe_allow_html=True)
                    
                    with col4:
                        st.markdown("""
                            <div style='background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%); padding: 1.5rem; border-radius: 16px; text-align: center;'>
                                <h3 style='color: white !important; -webkit-text-fill-color: white !important; font-size: 2rem; margin: 0;'>📊</h3>
                                <p style='color: rgba(255,255,255,0.9); margin: 0.5rem 0 0 0;'>Analytics</p>
                            </div>
                        """, unsafe_allow_html=True)
                    
                    st.markdown("<br><br>", unsafe_allow_html=True)
                    
                    # Display orders table
                    st.markdown("### 📋 Order Details")
                    st.dataframe(
                        df,
                        use_container_width=True,
                        hide_index=True,
                        height=400
                    )
                else:
                    st.markdown("""
                        <div style='text-align: center; padding: 4rem 2rem; background: #f8fafc; border-radius: 16px; margin: 2rem 0;'>
                            <h2 style='color: #64748b; font-size: 3rem;'>📦</h2>
                            <h3 style='color: #475569; margin-top: 1rem;'>No orders yet</h3>
                            <p style='color: #94a3b8; margin-bottom: 1.5rem;'>Start shopping to see your orders here</p>
                            <a href='#' style='color: #667eea; text-decoration: none; font-weight: 600;'>Browse Products →</a>
                        </div>
                    """, unsafe_allow_html=True)
            else:
                st.error("⚠️ Failed to load orders. Please try again.")
        except Exception as e:
            st.error(f"⚠️ Error loading orders: {e}")
    else:
        st.markdown("""
            <div style='text-align: center; padding: 4rem 2rem; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 16px; margin: 2rem 0;'>
                <h2 style='color: white !important; -webkit-text-fill-color: white !important; font-size: 3rem;'>🔐</h2>
                <h3 style='color: white !important; -webkit-text-fill-color: white !important; margin-top: 1rem;'>Login Required</h3>
                <p style='color: rgba(255,255,255,0.9); margin-top: 1rem;'>Please login to view your order history</p>
            </div>
        """, unsafe_allow_html=True)

# --- FOOTER ---
st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown("""
    <div style='text-align: center; padding: 2rem; background: #f8fafc; border-radius: 16px; margin-top: 4rem;'>
        <p style='color: #94a3b8; margin: 0;'>© 2025 NeuroKart • Intelligent Commerce Platform</p>
        <p style='color: #cbd5e1; font-size: 0.875rem; margin-top: 0.5rem;'>Powered by AI • Made with ❤️</p>
    </div>
""", unsafe_allow_html=True)