
import streamlit as st
import time
from assistant import get_ai_response
import hashlib
from PIL import Image
from classifier import classify_waste
from sorting import get_sorting_info

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="WasteSense AI | AI-Based Waste Segregation",
    page_icon="♻️",
    layout="wide"
)

# ---------------- SESSION DATA ----------------
if "scan_count" not in st.session_state:
    st.session_state.scan_count = 0

if "category_counts" not in st.session_state:
    st.session_state.category_counts = {}

if "result" not in st.session_state:
    st.session_state.result = None

if "sorted_key" not in st.session_state:
    st.session_state.sorted_key = None

# ---------------- CUSTOM DESIGN ----------------
st.markdown("""
<style>
:root { --mint:#b7f36b; --green:#79d85b; --muted:#a9bea9; }
.stApp {
    background:
      radial-gradient(ellipse at 15% 0%, rgba(83,145,54,.28), transparent 38%),
      radial-gradient(ellipse at 90% 18%, rgba(24,105,66,.22), transparent 35%),
      linear-gradient(135deg, #07140f 0%, #0b1d15 48%, #10251a 100%);
    color: #eef7ed;
}
[data-testid="stHeader"] { background: rgba(5,15,10,.35); }
.block-container { padding-top: 1.5rem; padding-bottom: 2rem; max-width: 1450px; }
section[data-testid="stSidebar"] { background: linear-gradient(180deg,#08150f,#10271a); border-right:1px solid rgba(190,255,170,.13); }
section[data-testid="stSidebar"] * { color:#e9f5e7; }
.main-header {
    background: linear-gradient(110deg,rgba(25,66,39,.88),rgba(16,47,31,.72));
    border:1px solid rgba(190,255,170,.22); border-radius:22px;
    padding:26px 30px; margin:4px 0 24px;
    box-shadow:0 16px 45px rgba(0,0,0,.24), inset 0 1px 0 rgba(255,255,255,.08);
}
.main-header h1 { color:#f4fff0; font-size:34px; font-weight:750; margin:0 0 5px; letter-spacing:-.7px; }
.main-header p { color:#c1d9bd; margin:4px 0; font-size:14px; }
.eyebrow { color:var(--mint); font-size:11px; letter-spacing:2px; text-transform:uppercase; font-weight:700; }
.section-heading { color:#e8f7e5; font-size:21px; font-weight:700; margin:24px 0 14px; }
.metric-card,.bin-card,.panel-card {
    background:linear-gradient(145deg,rgba(35,70,45,.72),rgba(13,35,24,.78));
    border:1px solid rgba(187,239,164,.18); border-radius:17px;
    box-shadow:0 10px 28px rgba(0,0,0,.20), inset 0 1px 0 rgba(255,255,255,.06);
    backdrop-filter:blur(14px);
}
.metric-card { padding:19px 20px; min-height:112px; }
.metric-label { color:#b5cbb1; font-size:12px; }
.metric-value { color:#f2ffe9; font-size:28px; font-weight:750; margin-top:9px; }
.metric-note { color:#9fdb75; font-size:11px; margin-top:3px; }
.bin-card { padding:18px 12px; text-align:center; min-height:135px; transition:transform .2s ease,border-color .2s ease; }
.bin-card:hover { transform:translateY(-4px); border-color:rgba(183,243,107,.55); }
.bin-icon { font-size:29px; }
.bin-name { font-size:16px; font-weight:700; margin-top:8px; }
.bin-description { font-size:11px; color:#b1c6ad; margin-top:5px; }
.panel-card { padding:18px; }
.stButton > button { background:linear-gradient(100deg,#a4e85c,#62bd48); color:#102313; border:0; border-radius:10px; font-weight:700; min-height:42px; }
.stButton > button:hover { background:linear-gradient(100deg,#baf77a,#7bd75b); color:#102313; border:0; }
.stTextInput input,.stTextArea textarea,.stSelectbox div[data-baseweb="select"] { background:#10251a; color:#eef7ed; }
[data-testid="stFileUploader"] { background:rgba(28,59,39,.45); border:1px dashed rgba(183,243,107,.35); border-radius:14px; padding:10px; }
[data-testid="stMetric"] { background:rgba(30,62,40,.55); border:1px solid rgba(183,243,107,.15); padding:12px; border-radius:12px; }
hr { border-color:rgba(190,230,175,.16); }
footer { visibility:hidden; }
</style>
""", unsafe_allow_html=True)

# ---------------- HEADER ----------------
st.markdown("""
<div class="main-header">
    <div class="eyebrow">INTELLIGENT WASTE IDENTIFICATION</div>
    <h1>♻️ WasteSense AI</h1>
    <p><strong>AI-Based Waste Segregation System</strong></p>
    <p>Identify waste. Understand its category. Choose the right disposal path.</p>
</div>
""", unsafe_allow_html=True)

# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.markdown("## ♻️ WasteSense AI")
    st.caption("Smart Waste Management")
    st.divider()

    page = st.radio(
        "Navigation",
        ["Dashboard", "Classify Waste", "AI Assistant", "About Project"],
        key="main_navigation"
    )

    st.divider()
    st.caption("AI-powered waste classification")
    st.caption("Software-based sorting simulation")

# ---------------- DASHBOARD ----------------
if page == "Dashboard":
    st.markdown('<div class="section-heading">Overview <span style="color:#9fdb75;font-size:13px;font-weight:400"> / Live project snapshot</span></div>', unsafe_allow_html=True)

    last_category = st.session_state.result["category"].upper() if st.session_state.result else "—"
    recyclable_names = {"paper", "cardboard", "glass", "metal", "plastic"}
    recyclable_count = sum(v for k, v in st.session_state.category_counts.items() if k.lower() in recyclable_names)
    non_recyclable_count = st.session_state.category_counts.get("trash", 0)

    metrics = st.columns(4)
    metric_items = [
        ("TOTAL ITEMS ANALYSED", st.session_state.scan_count, "Image scans this session"),
        ("WASTE CATEGORIES", "06", "Supported by the AI model"),
        ("RECYCLABLE IDENTIFIED", recyclable_count, "Paper, cardboard, glass, metal, plastic"),
        ("LAST DETECTED", last_category, "Most recent classification"),
    ]
    for col, (label, value, note) in zip(metrics, metric_items):
        with col:
            st.markdown(f'''<div class="metric-card"><div class="metric-label">{label}</div><div class="metric-value">{value}</div><div class="metric-note">{note}</div></div>''', unsafe_allow_html=True)

    left, right = st.columns([1.55, 1])
    with left:
        st.markdown('<div class="section-heading">Waste category analytics</div>', unsafe_allow_html=True)
        if st.session_state.category_counts:
            st.bar_chart(st.session_state.category_counts, color="#9fdb75", height=260)
        else:
            st.markdown('<div class="panel-card"><p style="color:#d9e9d4;margin:0">Your category analytics will appear here after the first image classification.</p><p style="color:#9fdb75;font-size:12px">Upload a waste image to start building your scan insights.</p></div>', unsafe_allow_html=True)
    with right:
        st.markdown('<div class="section-heading">Latest AI activity</div>', unsafe_allow_html=True)
        if st.session_state.result:
            result = st.session_state.result
            st.markdown(f'''<div class="panel-card"><div style="color:#a9bea9;font-size:11px">LATEST CLASSIFICATION</div><h2 style="color:#d8ffad;margin:8px 0">{result['category'].upper()}</h2><p style="color:#e8f7e5;margin:0">Confidence score: <b>{result['confidence']:.2f}%</b></p><p style="color:#b5cbb1;margin:8px 0 0">Recommended destination: {result['sorting']['bin']}</p></div>''', unsafe_allow_html=True)
        else:
            st.markdown('<div class="panel-card"><h3 style="color:#e8f7e5">No recent activity</h3><p style="color:#b5cbb1">Your latest waste scan and recommended bin will be shown here.</p></div>', unsafe_allow_html=True)
        st.caption(f"Non-recyclable items identified: {non_recyclable_count}")

    st.markdown('<div class="section-heading">Segregation destinations</div>', unsafe_allow_html=True)
    bins = [
        ("🔵", "Blue Bin", "Recyclable dry waste", "#75aaff"),
        ("🟢", "Green Bin", "Organic waste", "#8be08b"),
        ("🔴", "Red Bin", "Residual waste", "#ff8585"),
        ("🟡", "Yellow Bin", "Special waste", "#f4d36c")
    ]
    bin_columns = st.columns(4)
    for column, item in zip(bin_columns, bins):
        with column:
            st.markdown(f'''<div class="bin-card"><div class="bin-icon">{item[0]}</div><div class="bin-name" style="color:{item[3]}">{item[1]}</div><div class="bin-description">{item[2]}</div></div>''', unsafe_allow_html=True)
    st.caption("Note: Organic and special waste are shown as additional destinations; the current AI model does not classify these separately.")

    st.caption("To analyse an item, open **Classify Waste** from the sidebar.")

# ---------------- CLASSIFICATION PAGE ----------------
elif page == "Classify Waste":

    st.markdown(
        '<div class="section-heading">📷 AI Waste Classification</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Upload an image of waste. The AI model will identify its category "
        "and recommend a suitable disposal bin."
    )

    uploaded_file = st.file_uploader(
        "Choose a waste image",
        type=["jpg", "jpeg", "png"]
    )

    if uploaded_file is not None:

        image_bytes = uploaded_file.getvalue()
        image_key = hashlib.sha256(image_bytes).hexdigest()

        if (
            st.session_state.result
            and st.session_state.result["image_key"] != image_key
        ):
            st.session_state.result = None
            st.session_state.sorted_key = None

        image = Image.open(uploaded_file).convert("RGB")

        left, right = st.columns([1.1, 1])

        with left:
            st.markdown("#### Uploaded Image")
            st.image(image, use_container_width=True)

        with right:
            st.markdown("#### AI Analysis")

            if st.button("🔍 Classify Waste", type="primary"):

                with st.spinner("AI is analysing the image..."):
                    try:
                        prediction = classify_waste(image)
                        category = prediction["category"]
                        confidence = prediction["confidence"]

                        sorting = get_sorting_info(category)

                        st.session_state.result = {
                            "category": category,
                            "confidence": confidence,
                            "sorting": sorting,
                            "image_key": image_key
                        }

                        st.session_state.scan_count += 1

                        st.session_state.category_counts[category] = (
                            st.session_state.category_counts.get(category, 0) + 1
                        )

                        st.session_state.sorted_key = None

                    except Exception as error:
                        st.error(f"Classification error: {error}")

            if (
                st.session_state.result
                and st.session_state.result["image_key"] == image_key
            ):

                result = st.session_state.result
                sorting = result["sorting"]

                st.success("AI Classification Completed!")

                st.metric(
                    "Detected Category",
                    result["category"].upper()
                )

                st.metric(
                    "Confidence Score",
                    f"{result['confidence']:.2f}%"
                )

                st.markdown("#### Segregation Recommendation")

                st.info(f"Recommended Bin: {sorting['bin']}")

                st.write(f"**Waste Type:** {sorting['type']}")
                st.write(f"**Disposal Advice:** {sorting['action']}")

                st.caption(
                    "AI predictions may be incorrect. "
                    "Verify the result before disposal."
                )

        # ---------------- SORTING SIMULATION ----------------
        if (
            st.session_state.result
            and st.session_state.result["image_key"] == image_key
        ):

            st.divider()
            st.markdown(
                '<div class="section-heading">⚙️ Automatic Sorting Simulation</div>',
                unsafe_allow_html=True
            )

            if st.button("▶ Start Automatic Sorting", type="primary"):

                progress = st.progress(0)
                status = st.empty()

                steps = [
                    "Identifying waste image...",
                    "AI classification completed...",
                    "Selecting appropriate sorting bin...",
                    "Directing waste to selected bin..."
                ]

                for index, step in enumerate(steps):
                    status.info(step)
                    progress.progress((index + 1) * 25)
                    time.sleep(0.6)

                st.session_state.sorted_key = image_key

                status.success(
                    f"Sorting simulation completed! "
                    f"Waste directed to {result['sorting']['bin']}."
                )

                st.balloons()

            if st.session_state.sorted_key == image_key:
                st.success(
                    f"✓ Sorting completed: {result['sorting']['bin']}"
                )

    else:
        st.info("Upload a waste image to begin classification.")

elif page == "AI Assistant":

    st.title("🤖 WasteSense AI Assistant")
    st.write("Ask me anything about waste segregation, recycling and waste management!")

    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []

    # Clear conversation
    if st.button("Clear Chat"):
        st.session_state.chat_messages = []
        st.rerun()

    # Display conversation
    for message in st.session_state.chat_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat input
    user_prompt = st.chat_input("Ask WasteSense AI a question...")

    if user_prompt:
        st.session_state.chat_messages.append(
            {"role": "user", "content": user_prompt}
        )

        with st.chat_message("user"):
            st.markdown(user_prompt)

        with st.chat_message("assistant"):
            with st.spinner("WasteSense AI is thinking..."):
                answer = get_ai_response(
                    st.session_state.chat_messages
                )
                st.markdown(answer)

        st.session_state.chat_messages.append(
            {"role": "assistant", "content": answer}
        )

# ---------------- ABOUT PAGE ----------------
elif page == "About Project":

    st.markdown(
        '<div class="section-heading">ℹ️ About WasteSense AI</div>',
        unsafe_allow_html=True
    )

    st.write("""
    WasteSense AI is an AI-based waste segregation project designed
    to identify waste materials from uploaded images and recommend
    suitable disposal methods.

    **Main Modules**

    1. Image Upload Module
    2. AI Waste Classification Module
    3. Waste Category Identification
    4. Disposal Recommendation Module
    5. Automatic Sorting Simulation
    """)

    st.info(
        "The current prototype uses a pretrained image classification "
        "model and a software-based sorting simulation. "
        "Physical hardware is not connected."
    )

# ---------------- FOOTER ----------------
st.divider()

st.markdown(
    "<center><small>♻️ WasteSense AI | AI-Based Waste Segregation System</small></center>",
    unsafe_allow_html=True
)
