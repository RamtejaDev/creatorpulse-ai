import streamlit as st
import os
import json
import re
import wikipedia
import gspread
from google.oauth2.service_account import Credentials
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process, LLM
from crewai.tools import tool
from ddgs import DDGS

# 1. పేజీ కాన్ఫిగరేషన్
st.set_page_config(
    page_title="CreatorPulse AI - Viral Script Factory",
    page_icon="🎬",
    layout="wide"
)
load_dotenv()

# ==========================================
# Google Sheets డేటాబేస్ కనెక్షన్ (Backend DB)
# ==========================================
@st.cache_resource
def get_google_sheet():
    try:
        scopes = [
            "https://googleapis.com",
            "https://googleapis.com"
        ]
        service_account_info = json.loads(st.secrets["GCP_SERVICE_ACCOUNT"])
        creds = Credentials.from_service_account_info(service_account_info, scopes=scopes)
        client = gspread.authorize(creds)
        sheet = client.open("CreatorPulse_Users").sheet1
        return sheet
    except Exception as e:
        st.error(f"Database Connection Error: {e}")
        return None

def get_or_create_user(sheet, email):
    """యూజర్ ఇమెయిల్ చెక్ చేసి, లేకపోతే కొత్తగా 2 క్రెడిట్స్‌తో రిజిస్టర్ చేస్తుంది."""
    email = email.strip().lower()
    records = sheet.get_all_records()
    for idx, row in enumerate(records, start=2):
        if str(row.get("email", "")).strip().lower() == email:
            return {
                "row": idx,
                "email": email,
                "credits": int(row.get("credits", 0)),
                "is_pro": str(row.get("is_pro", "NO")).strip().upper() == "YES"
            }
    sheet.append_row([email, 2, "NO", ""])
    new_row_idx = len(records) + 2
    return {"row": new_row_idx, "email": email, "credits": 2, "is_pro": False}

def update_user_usage(sheet, row_idx, new_credits, topic):
    """యూజర్ వాడిన తర్వాత Google Sheet లో క్రెడిట్స్ మరియు లాస్ట్ టాపిక్ అప్‌డేట్ చేస్తుంది."""
    sheet.update_cell(row_idx, 2, new_credits)
    sheet.update_cell(row_idx, 4, topic)

# ==========================================
# Email Login Screen (Gatekeeper)
# ==========================================
sheet = get_google_sheet()

if "user_email" not in st.session_state:
    st.session_state.user_email = None

if not st.session_state.user_email:
    st.title("🎬 CreatorPulse AI - Viral Script Factory")
    st.subheader("తెలుగు & ఇంగ్లీష్ క్రియేటర్ల కోసం AI కంటెంట్ ఫ్యాక్టరీ")
    st.write("ప్రారంభించడానికి మీ Email ID ఎంటర్ చేయండి (**2 ఉచిత వీడియో కిట్స్** పొందండి):")
    
    col_login, _ = st.columns([2, 2])
    with col_login:
        email_input = st.text_input("మీ Email ID:", placeholder="example@gmail.com")
        if st.button("🚀 Start Creating for Free", type="primary", use_container_width=True):
            if re.match(r"[^@]+@[^@]+\.[^@]+", email_input.strip()):
                st.session_state.user_email = email_input.strip().lower()
                st.rerun()
            else:
                st.error("⚠️ దయచేసి సరైన Email ID ఎంటర్ చేయండి.")
    st.stop()

user_data = get_or_create_user(sheet, st.session_state.user_email)

# ==========================================
# సైడ్‌బార్ (Controls & Monetization)
# ==========================================
with st.sidebar:
    st.title("🎬 CreatorPulse AI")
    st.caption(f"👤 Logged in: **{user_data['email']}**")
    if st.button("Logout", size="small"):
        st.session_state.user_email = None
        st.rerun()
    st.divider()

    platform = st.selectbox("ప్లాట్‌ఫారమ్ (Platform):", ["Instagram Reels / YouTube Shorts (60s)", "YouTube Long Video (5-8 Mins)"])
    language = st.selectbox("స్క్రిప్ట్ భాష (Language):", ["Telugu + English Mix (Tenglish)", "Pure Telugu (తెలుగు)", "English"])
    tone = st.selectbox("వీడియో శైలి (Tone):", ["Energetic & Viral", "Educational & Clear", "Storytelling & Emotional", "Funny & Engaging"])
    
    st.divider()
    if user_data["is_pro"]:
        st.success("🌟 PRO PLAN ACTIVE (Unlimited Access)")
    else:
        st.info(f"🎁 మిగిలిన ఉచిత క్రెడిట్స్: **{user_data['credits']} / 2**")
        with st.expander("💎 Upgrade to PRO (₹299/Month)"):
            st.write("అన్‌లిమిటెడ్ వైరల్ స్క్రిప్ట్స్ & థంబ్‌నెయిల్ ఐడియాల కోసం:")
            st.markdown("[👉 Pay ₹299 via UPI / Razorpay](https://razorpay.com)")
            st.caption("పేమెంట్ పూర్తయ్యాక మీ ఇమెయిల్‌కు 5 నిమిషాల్లో PRO యాక్సెస్ యాక్టివేట్ అవుతుంది.")
            if st.button("🔄 Refresh PRO Status"):
                st.rerun()

# ==========================================
# మెయిన్ డ్యాష్‌బోర్డ్
# ==========================================
st.title("🚀 YouTube & Insta Viral Script Factory")
st.write("మీ వీడియో ఐడియా ఇవ్వండి—మా **4 AI Agents టీమ్** మీ కోసం ట్రెండ్ రీసెర్చ్, వైరల్ స్క్రిప్ట్, థంబ్‌నెయిల్ ఐడియాలు, మరియు SEO టైటిల్స్ సిద్ధం చేస్తుంది!")

col1, col2 = st.columns([3, 1])
with col1:
    video_topic = st.text_input(
        "మీ వీడియో టాపిక్ ఏంటి?",
        placeholder="ఉదాహరణ: 2026 లో AI వాడి ఇంటి నుండే డబ్బులు సంపాదించడం ఎలా?"
    )
with col2:
    target_audience = st.text_input("ఎవరి కోసం? (Target Audience)", value="తెలుగు యువత & విద్యార్థులు")

generate_btn = st.button("🔥 Generate Viral Video Kit", type="primary", use_container_width=True)

if generate_btn:
    if not video_topic:
        st.warning("⚠️ దయచేసి ముందుగా మీ వీడియో టాపిక్ ఎంటర్ చేయండి!")
    elif not user_data["is_pro"] and user_data["credits"] <= 0:
        st.error("🔒 మీ 2 ఉచిత క్రెడిట్స్ పూర్తయ్యాయి! కొనసాగించడానికి ఎడమ వైపు ఉన్న 'Upgrade to PRO' క్లిక్ చేయండి.")
    else:
        if not user_data["is_pro"]:
            new_credits = max(0, user_data["credits"] - 1)
            update_user_usage(sheet, user_data["row"], new_credits, video_topic)
        else:
            update_user_usage(sheet, user_data["row"], user_data["credits"], video_topic)

        with st.status("🤖 4 AI Agents మీ వైరల్ వీడియో కిట్ తయారు చేస్తున్నాయి...", expanded=True) as status:
            groq_llm = LLM(model="groq/openai/gpt-oss-120b", api_key=os.getenv("GROQ_API_KEY"))
            gemini_llm = LLM(model="gemini/gemini-3.5-flash-lite", api_key=os.getenv("GEMINI_API_KEY"))

            @tool("Viral Trend Search")
            def trend_search(query: str) -> str:
                """ట్రెండింగ్ సమాచారం కోసం సెర్చ్ చేస్తుంది."""
                try:
                    res = list(DDGS(timeout=5).text(query, max_results=3))
                    if res: return str(res)
                except Exception: pass
                try: return wikipedia.summary(query, sentences=3)
                except Exception: return "Focus on high-retention hooks and practical value."

            st.write("🔍 **Agent 1 (Trend Researcher):** వైరల్ యాంగిల్స్ వెతుకుతోంది...")
            researcher = Agent(
                role="Viral Trend Researcher",
                goal="టాపిక్ మీద ఆసక్తికరమైన ఫ్యాక్ట్స్ మరియు వైరల్ యాంగిల్స్ సేకరించడం",
                backstory="నువ్వు YouTube మరియు Instagram అల్గారిథమ్ నిపుణుడివి.",
                tools=[trend_search], llm=groq_llm
            )

            st.write("✍️ **Agent 2 (Viral Script Writer):** పవర్‌ఫుల్ హుక్ & స్క్రిప్ట్ రాస్తోంది...")
            script_writer = Agent(
                role="Viral Script Writer",
                goal=f"{language} భాషలో {platform} కోసం {tone} శైలిలో పూర్తి స్క్రిప్ట్ రాయడం",
                backstory="నువ్వు మిలియన్ వ్యూస్ తెచ్చే కంటెంట్ రైటర్‌వి. మొదటి 3 సెకన్లలో వీక్షకులను కట్టిపడేసే Hooks రాయడంలో దిట్ట.",
                llm=gemini_llm
            )

            st.write("🎨 **Agent 3 (Thumbnail Director):** క్లిక్-వర్తీ థంబ్‌నెయిల్ ఐడియాలు డిజైన్ చేస్తోంది...")
            thumbnail_agent = Agent(
                role="Thumbnail & Visual Director",
                goal="హై-CTR (Click Through Rate) ఇచ్చే 3 థంబ్‌నెయిల్ కాన్సెప్ట్స్ ఇవ్వడం",
                backstory="నువ్వు టాప్ యూట్యూబర్లకు థంబ్‌నెయిల్స్ డిజైన్ చేసే క్రియేటివ్ డైరెక్టర్‌వి.",
                llm=gemini_llm
            )

            st.write("📈 **Agent 4 (SEO Growth Hacker):** టైటిల్స్ & హ్యాష్‌ట్యాగ్స్ సిద్ధం చేస్తోంది...")
            seo_agent = Agent(
                role="YouTube & Insta SEO Specialist",
                goal="వైరల్ టైటిల్స్, వీడియో డిస్క్రిప్షన్ మరియు హ్యాష్‌ట్యాగ్స్ ఇవ్వడం",
                backstory="నువ్వు డిజిటల్ మార్కెటింగ్ & SEO నిపుణుడివి.",
                llm=gemini_llm
            )

            t1 = Task(
                description=f"'{video_topic}' పై {target_audience} కోసం 3 ఆసక్తికరమైన పాయింట్లు రీసెర్చ్ చెయ్యి.",
                expected_output="3 ముఖ్యమైన రీసెర్చ్ పాయింట్లు.",
                agent=researcher
            )
            t2 = Task(
                description=(
                    f"రీసెర్చ్ ఆధారంగా {platform} కోసం {language} లో పూర్తి స్క్రిప్ట్ రాయి. "
                    "ఇందులో స్పష్టంగా: 1) 3-Second Viral Hook, 2) Main Body, 3) Call to Action (CTA) ఉండాలి."
                ),
                expected_output="పూర్తి వీడియో స్క్రిప్ట్.",
                agent=script_writer,
                context=[t1]
            )
            t3 = Task(
                description=f"'{video_topic}' వీడియో కోసం 3 ఆకర్షణీయమైన థంబ్‌నెయిల్ ఐడియాలు (బ్యాక్‌గ్రౌండ్ ఏం ఉండాలి, థంబ్‌నెయిల్ మీద ఏ 3-4 పదాలు రాయాలి) ఇవ్వు.",
                expected_output="3 థంబ్‌నెయిల్ కాన్సెప్ట్స్.",
                agent=thumbnail_agent,
                context=[t2]
            )
            t4 = Task(
                description=f"'{video_topic}' కోసం 5 వైరల్ టైటిల్స్, ఒక చిన్న డిస్క్రిప్షన్, మరియు 10 ట్రెండింగ్ హ్యాష్‌ట్యాగ్స్ ఇవ్వు.",
                expected_output="SEO టైటిల్స్, డిస్క్రిప్షన్ మరియు హ్యాష్‌ట్యాగ్స్.",
                agent=seo_agent,
                context=[t2]
            )

            crew = Crew(
                agents=[researcher, script_writer, thumbnail_agent, seo_agent],
                tasks=[t1, t2, t3, t4],
                process=Process.sequential
            )
            crew.kickoff()

            status.update(label="✅ మీ వైరల్ వీడియో కిట్ సిద్ధమైంది!", state="complete", expanded=False)

        # ఫలితాలను ప్రొఫెషనల్ ట్యాబ్స్‌లో చూపించడం
        st.divider()
        tab1, tab2, tab3 = st.tabs(["📜 Viral Script", "🎨 Thumbnail Ideas", "📈 Titles & SEO"])

        with tab1:
            st.subheader("🎬 మీ వీడియో స్క్రిప్ట్")
            st.markdown(t2.output.raw)

        with tab2:
            st.subheader("🖼️ 3 High-CTR థంబ్‌నెయిల్ ఐడియాలు")
            st.markdown(t3.output.raw)

        with tab3:
            st.subheader("🚀 వైరల్ టైటిల్స్ & హ్యాష్‌ట్యాగ్స్")
            st.markdown(t4.output.raw)

        # మొత్తం కిట్ ఒకే ఫైల్‌గా డౌన్‌లోడ్
        full_kit = f"# VIRAL VIDEO KIT: {video_topic}\n\n## 1. SCRIPT\n{t2.output.raw}\n\n## 2. THUMBNAILS\n{t3.output.raw}\n\n## 3. SEO & TITLES\n{t4.output.raw}"
        st.download_button(
            label="📥 Download Complete Creator Kit (.md)",
            data=full_kit,
            file_name="viral_video_kit.md",
            mime="text/markdown",
            type="primary"
        )
