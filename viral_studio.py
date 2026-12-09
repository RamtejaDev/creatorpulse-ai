import streamlit as st
import os
import wikipedia
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process, LLM
from crewai.tools import tool
from ddgs import DDGS

# 1. పేజీ కాన్ఫిగరేషన్ (SaaS Branding)
st.set_page_config(
    page_title="CreatorPulse AI - Viral Script Factory",
    page_icon="🎬",
    layout="wide"
)
load_dotenv()

# 2. ఫ్రీ ట్రయల్ & ప్రో యాక్సెస్ లాజిక్ (SaaS Monetization System)
if "free_uses" not in st.session_state:
    st.session_state.free_uses = 2  # ప్రతి యూజర్‌కు 2 ఉచిత క్రెడిట్స్
if "is_pro" not in st.session_state:
    st.session_state.is_pro = False

# ==========================================
# సైడ్‌బార్ (Controls & Monetization)
# ==========================================
with st.sidebar:
    st.title("🎬 CreatorPulse AI")
    st.caption("తెలుగు & ఇంగ్లీష్ క్రియేటర్ల కోసం AI కంటెంట్ ఫ్యాక్టరీ")
    st.divider()

    platform = st.selectbox("ప్లాట్‌ఫారమ్ (Platform):", ["Instagram Reels / YouTube Shorts (60s)", "YouTube Long Video (5-8 Mins)"])
    language = st.selectbox("స్క్రిప్ట్ భాష (Language):", ["Telugu + English Mix (Tenglish)", "Pure Telugu (తెలుగు)", "English"])
    tone = st.selectbox("వీడియో శైలి (Tone):", ["Energetic & Viral", "Educational & Clear", "Storytelling & Emotional", "Funny & Engaging"])
    
    st.divider()
    # క్రెడిట్స్ & అప్‌గ్రేడ్ బాక్స్
    if st.session_state.is_pro:
        st.success("🌟 PRO PLAN ACTIVE (Unlimited Access)")
    else:
        st.info(f"🎁 మిగిలిన ఉచిత క్రెడిట్స్: **{st.session_state.free_uses} / 2**")
        with st.expander("💎 Upgrade to PRO (₹299/Month)"):
            st.write("అన్‌లిమిటెడ్ వైరల్ స్క్రిప్ట్స్ & థంబ్‌నెయిల్ ఐడియాల కోసం:")
            # ఇక్కడ భవిష్యత్తులో మీ అసలు Razorpay లింక్ పెట్టవచ్చు
            st.markdown("[👉 Pay ₹299 via UPI / Razorpay](https://razorpay.com)")
            pro_code = st.text_input("పేమెంట్ తర్వాత వచ్చిన Access Code ఎంటర్ చేయండి:", type="password")
            if st.button("Activate PRO"):
                if pro_code == "PRO2026":  # డెమో సీక్రెట్ కోడ్
                    st.session_state.is_pro = True
                    st.rerun()
                else:
                    st.error("తప్పు కోడ్! దయచేసి సరిచూసుకోండి.")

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
    elif not st.session_state.is_pro and st.session_state.free_uses <= 0:
        st.error("🔒 మీ 2 ఉచిత క్రెడిట్స్ పూర్తయ్యాయి! కొనసాగించడానికి ఎడమ వైపు ఉన్న 'Upgrade to PRO' క్లిక్ చేయండి.")
    else:
        # క్రెడిట్ తగ్గించడం
        if not st.session_state.is_pro:
            st.session_state.free_uses -= 1

        with st.status("🤖 4 AI Agents మీ వైరల్ వీడియో కిట్ తయారు చేస్తున్నాయి...", expanded=True) as status:
            # Hybrid LLMs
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

            # 4 ప్రత్యేక ఏజెంట్లు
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

            # పనులు (Tasks)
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
