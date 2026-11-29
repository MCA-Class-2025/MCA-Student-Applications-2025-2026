import re
import io
from datetime import datetime
from urllib.parse import urlparse

import pandas as pd
import plotly.express as px
import streamlit as st
from gtts import gTTS


# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Fake Website Detection",
    page_icon="🛡️",
    layout="wide"
)


# ==================================================
# 2. CUSTOM CSS - BLUE THEME
# ==================================================

st.markdown("""
<style>
.stApp {
    background: linear-gradient(180deg, #eef6ff, #d8e9fb);
    color: #111827;
}

h1, h2, h3, h4 {
    color: #0b1f5c !important;
    font-weight: 800 !important;
}

section[data-testid="stSidebar"] {
    background: #f3f8ff;
    border-right: 2px solid #2f6fd0;
}

section[data-testid="stSidebar"] * {
    color: #0b1f5c !important;
}

.stButton > button,
.stDownloadButton > button {
    background: #0b6fd6;
    color: white !important;
    border: none;
    border-radius: 8px;
    font-weight: bold;
    padding: 10px 18px;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background: #0857ab;
    color: white !important;
}

div[data-testid="stMetric"] {
    background: white;
    border: 2px solid #2f6fd0;
    padding: 16px;
    border-radius: 12px;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: white;
    border: 2px solid #2f6fd0 !important;
    border-radius: 12px !important;
}

div[data-testid="stAlert"] {
    border-radius: 10px;
}

div[data-testid="stChatMessage"] {
    background: white;
    border: 1px solid #93c5fd;
    border-radius: 10px;
}

div[data-testid="stDataFrame"],
div[data-testid="stPlotlyChart"] {
    background: white;
    border: 1px solid #93c5fd;
    border-radius: 10px;
    padding: 5px;
}

hr {
    border-color: #93c5fd !important;
}
</style>
""", unsafe_allow_html=True)


# ==================================================
# 3. LANGUAGE SUPPORT
# ==================================================

LANGUAGES = {
    "English": "en",
    "Hindi": "hi",
    "Marathi": "mr"
}

TRANSLATIONS = {
    "English": {
        "title": "Fake Website Detection System",
        "subtitle": "AI-Assisted Cybersecurity and Phishing Risk Analysis",
        "url": "Enter Website URL",
        "scan": "Scan Website",
        "chat": "AI Chat",
        "notifications": "Notifications",
        "fusion": "Data Fusion",
        "statistics": "Statistics",
        "speech": "Text-to-Speech",
        "history": "Scan History",
        "empty": "No scan history available yet."
    },
    "Hindi": {
        "title": "फर्जी वेबसाइट पहचान प्रणाली",
        "subtitle": "AI आधारित साइबर सुरक्षा और फ़िशिंग जोखिम विश्लेषण",
        "url": "वेबसाइट URL दर्ज करें",
        "scan": "वेबसाइट स्कैन करें",
        "chat": "AI चैट",
        "notifications": "सूचनाएँ",
        "fusion": "डेटा फ्यूजन",
        "statistics": "आँकड़े",
        "speech": "टेक्स्ट से आवाज़",
        "history": "स्कैन इतिहास",
        "empty": "अभी तक कोई स्कैन इतिहास उपलब्ध नहीं है।"
    },
    "Marathi": {
        "title": "बनावट वेबसाइट शोध प्रणाली",
        "subtitle": "AI आधारित सायबर सुरक्षा आणि फिशिंग जोखीम विश्लेषण",
        "url": "वेबसाइट URL टाका",
        "scan": "वेबसाइट स्कॅन करा",
        "chat": "AI चॅट",
        "notifications": "सूचना",
        "fusion": "डेटा फ्युजन",
        "statistics": "आकडेवारी",
        "speech": "मजकूर ते आवाज",
        "history": "स्कॅन इतिहास",
        "empty": "अद्याप स्कॅन इतिहास उपलब्ध नाही."
    }
}


# ==================================================
# 4. SESSION STATE
# ==================================================

if "scan_history" not in st.session_state:
    st.session_state.scan_history = []

if "notifications" not in st.session_state:
    st.session_state.notifications = []

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


# ==================================================
# 5. WEBSITE RISK ANALYSIS
# ==================================================

def check_website(url):
    """
    Basic URL heuristic risk checker.
    This is not a trained machine-learning model.
    """

    url = str(url).strip()
    reasons = []
    score = 0

    if not url:
        return {
            "url": url,
            "status": "Invalid URL",
            "risk_score": 100,
            "reasons": ["URL is empty"]
        }

    if not re.match(r"^https?://", url, re.IGNORECASE):
        url = "https://" + url

    try:
        parsed = urlparse(url)
        hostname = parsed.hostname or ""
    except Exception:
        return {
            "url": url,
            "status": "Invalid URL",
            "risk_score": 100,
            "reasons": ["Unable to parse URL"]
        }

    if not hostname or "." not in hostname:
        score += 40
        reasons.append("Invalid or unusual domain format")

    if parsed.scheme.lower() != "https":
        score += 10
        reasons.append("Website does not use HTTPS")

    if "@" in url:
        score += 25
        reasons.append("URL contains an @ symbol")

    if len(url) > 100:
        score += 10
        reasons.append("Unusually long URL")

    if hostname.count("-") >= 3:
        score += 10
        reasons.append("Domain contains multiple hyphens")

    suspicious_words = [
        "login", "verify", "account", "update",
        "secure", "password", "banking", "wallet",
        "free-gift", "prize", "claim", "urgent"
    ]

    lower_url = url.lower()

    for word in suspicious_words:
        if word in lower_url:
            score += 8
            reasons.append(
                f"Suspicious keyword detected: {word}"
            )

    suspicious_tlds = [
        ".zip", ".mov", ".click", ".top",
        ".xyz", ".work", ".gq", ".tk"
    ]

    if any(
        hostname.lower().endswith(tld)
        for tld in suspicious_tlds
    ):
        score += 15
        reasons.append("Domain uses a potentially risky TLD")

    ip_pattern = r"^(?:\d{1,3}\.){3}\d{1,3}$"

    if re.match(ip_pattern, hostname):
        score += 25
        reasons.append(
            "Website uses an IP address as its hostname"
        )

    score = min(score, 100)

    if score >= 40:
        status = "Potentially Fake / Suspicious"
    else:
        status = "No obvious warning signs"

    if not reasons:
        reasons.append(
            "No basic heuristic warning signs were detected"
        )

    return {
        "url": url,
        "status": status,
        "risk_score": score,
        "reasons": reasons
    }


# ==================================================
# 6. SAVE SCAN RESULTS AND NOTIFICATIONS
# ==================================================

def save_scan(result):
    record = {
        "Time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "URL": result["url"],
        "Status": result["status"],
        "Risk Score": result["risk_score"],
        "Reasons": "; ".join(result["reasons"])
    }

    st.session_state.scan_history.insert(0, record)

    # Create notification for suspicious websites
    if result["risk_score"] >= 40:
        notification = {
            "Time": record["Time"],
            "URL": result["url"],
            "Message": "🚨 Suspicious website detected!",
            "Risk Score": result["risk_score"],
            "Reasons": result["reasons"]
        }

        st.session_state.notifications.insert(0, notification)

        # Popup notification in Streamlit
        st.toast(
            f"🚨 Suspicious website detected! "
            f"Risk Score: {result['risk_score']}/100",
            icon="🚨"
        )
# ==================================================
# 7. FAKE WEBSITE ALERT POPUP
# ==================================================

def show_result(result):
    """Display scan results and an in-app alert."""

    st.subheader("Scan Result")

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Risk Score",
            f"{result['risk_score']} / 100"
        )

    with col2:
        if result["status"] == "Potentially Fake / Suspicious":
            st.error("🚨 " + result["status"])
        else:
            st.success("✅ " + result["status"])

    st.write("**Website:**", result["url"])

    # Alert when risk score is 40 or above
    if result["risk_score"] >= 40:
        st.toast(
            f"Suspicious website detected! "
            f"Risk Score: {result['risk_score']}/100",
            icon="🚨"
        )

        st.error(
            "🚨 FAKE WEBSITE ALERT! "
            "A suspicious website has been detected."
        )

        with st.container(border=True):
            st.subheader("🚨 Fake Website Alert")

            st.write("**Website:**", result["url"])

            st.write(
                "**Risk Score:**",
                f"{result['risk_score']}/100"
            )

            st.progress(result["risk_score"] / 100)

            st.warning(
                "Do not enter passwords, banking details, "
                "OTP codes, or other sensitive information "
                "unless you have verified the website."
            )

            st.markdown("### Risk Indicators")

            for reason in result["reasons"]:
                st.write(f"🔴 {reason}")

    else:
        st.success(
            "✅ No obvious warning signs were detected. "
            "This does not guarantee that the website is safe."
        )

    st.markdown("### Risk Indicators")

    for reason in result["reasons"]:
        st.write(f"- {reason}")

    st.info(
        "This result is based on basic URL rules. "
        "It does not confirm whether a website is genuine "
        "or fraudulent."
    )


# ==================================================
# 8. PAGE HEADER AND LANGUAGE SELECTION
# ==================================================

selected_language = st.sidebar.selectbox(
    "Select Language / भाषा / भाषा निवडा",
    list(LANGUAGES.keys())
)

t = TRANSLATIONS[selected_language]

st.title("🛡️ " + t["title"])
st.write(t["subtitle"])

st.caption(
    "Educational risk assessment only. "
    "A low score does not guarantee that a website is safe."
)


# ==================================================
# 9. NAVIGATION
# ==================================================

page = st.sidebar.radio(
    "Navigation",
    [
        "Website Scanner",
        "AI Chat",
        "Notifications",
        "Text-to-Speech",
        "Data Fusion",
        "Statistics",
        "Scan History"
    ]
)


# ==================================================
# MODULE 1: WEBSITE SCANNER
# ==================================================

if page == "Website Scanner":

    st.header("🔎 Website Risk Scanner")

    website_url = st.text_input(
        t["url"],
        placeholder="https://example.com"
    )

    if st.button(t["scan"]):

        if not website_url.strip():
            st.warning("Please enter a website URL.")

        else:
            result = check_website(website_url)
            save_scan(result)
            show_result(result)


# ==================================================
# MODULE 2: AI CHAT
# ==================================================

elif page == "AI Chat":

    st.header("💬 " + t["chat"])

    st.write(
        "Ask questions about suspicious URLs, phishing, "
        "website safety, and cybersecurity."
    )

    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    user_message = st.chat_input(
        "Enter your message"
    )

    if user_message:

        st.session_state.chat_history.append({
            "role": "user",
            "content": user_message
        })

        url_pattern = r"https?://[^\s]+|www\.[^\s]+"

        found_urls = re.findall(
            url_pattern,
            user_message,
            re.IGNORECASE
        )

        if found_urls:
            answers = []

            for url in found_urls:
                result = check_website(url)

                answers.append(
                    f"Website: {result['url']}\n"
                    f"Status: {result['status']}\n"
                    f"Risk score: {result['risk_score']}/100\n"
                    f"Indicators: "
                    f"{', '.join(result['reasons'])}"
                )

                # Also save suspicious URLs found in chat
                save_scan(result)

                if result["risk_score"] >= 40:
                    st.toast(
                        "Suspicious URL found in AI Chat!",
                        icon="🚨"
                    )

            response = "\n\n".join(answers)

        else:
            message_lower = user_message.lower()

            if any(
                word in message_lower
                for word in [
                    "phishing", "fake website", "suspicious"
                ]
            ):
                response = (
                    "Phishing websites attempt to trick users "
                    "into revealing passwords, banking details, "
                    "or other sensitive information. Check the "
                    "domain carefully and use official websites."
                )

            elif any(
                word in message_lower
                for word in ["https", "ssl", "certificate"]
            ):
                response = (
                    "HTTPS encrypts the connection between your "
                    "browser and a website, but HTTPS alone does "
                    "not prove that a website is trustworthy."
                )

            else:
                response = (
                    "I can help with basic website-risk checks "
                    "and cybersecurity guidance. Send a URL to "
                    "check its basic risk indicators. This chat "
                    "uses built-in rules and is not a full "
                    "generative AI assistant."
                )

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": response
        })

        st.rerun()


# ==================================================
# MODULE 3: NOTIFICATIONS
# ==================================================

elif page == "Notifications":

    st.header("🔔 " + t["notifications"])

    if not st.session_state.notifications:
        st.success("No suspicious website notifications yet.")

    else:
        st.warning(
            f"{len(st.session_state.notifications)} "
            "suspicious scan notification(s)"
        )

        for notification in st.session_state.notifications:

            with st.container(border=True):

                st.error(
                    "🚨 " + notification["Message"]
                )

                st.write(
                    f"**Time:** {notification['Time']}"
                )

                st.write(
                    f"**Risk Score:** "
                    f"{notification['Risk Score']}/100"
                )

                st.progress(
                    notification["Risk Score"] / 100
                )

        if st.button("Clear Notifications"):
            st.session_state.notifications = []
            st.rerun()


# ==================================================
# MODULE 4: TEXT-TO-SPEECH
# ==================================================

elif page == "Text-to-Speech":

    st.header("🔊 " + t["speech"])

    speech_text = st.text_area(
        "Enter text to convert into speech",
        placeholder="Enter your text here..."
    )

    speech_language = st.selectbox(
        "Voice Language",
        list(LANGUAGES.keys()),
        index=list(LANGUAGES.keys()).index(
            selected_language
        )
    )

    if st.button("Generate Audio"):

        if not speech_text.strip():
            st.warning("Please enter some text.")

        else:
            try:
                audio_buffer = io.BytesIO()

                tts = gTTS(
                    text=speech_text,
                    lang=LANGUAGES[speech_language]
                )

                tts.write_to_fp(audio_buffer)
                audio_buffer.seek(0)

                audio_data = audio_buffer.getvalue()

                st.audio(
                    audio_data,
                    format="audio/mp3"
                )

                st.download_button(
                    "Download Audio",
                    data=audio_data,
                    file_name="speech.mp3",
                    mime="audio/mpeg"
                )

            except Exception as error:
                st.error(
                    "Audio generation failed. Check your "
                    "internet connection and language support."
                )
                st.caption(str(error))


# ==================================================
# MODULE 5: DATA FUSION
# ==================================================

elif page == "Data Fusion":

    st.header("🔗 " + t["fusion"])

    st.write(
        "Upload a CSV dataset containing website URLs. "
        "The application combines the original dataset "
        "with URL risk analysis results."
    )

    uploaded_file = st.file_uploader(
        "Upload CSV Dataset",
        type=["csv"]
    )

    if uploaded_file is not None:

        try:
            df = pd.read_csv(uploaded_file)

            st.subheader("Dataset Preview")

            st.dataframe(
                df.head(10),
                use_container_width=True
            )

            url_columns = [
                column for column in df.columns
                if str(column).strip().lower() in [
                    "url", "website", "website_url",
                    "link", "domain"
                ]
            ]

            if not url_columns:
                st.error(
                    "No URL column found. Use a column named "
                    "URL, website, website_url, link, or domain."
                )

            else:
                selected_column = st.selectbox(
                    "Select URL Column",
                    url_columns
                )

                if st.button("Run Data Fusion"):

                    results = df[selected_column].apply(
                        check_website
                    )

                    df["Detection_Status"] = results.apply(
                        lambda item: item["status"]
                    )

                    df["Risk_Score"] = results.apply(
                        lambda item: item["risk_score"]
                    )

                    df["Risk_Indicators"] = results.apply(
                        lambda item: "; ".join(item["reasons"])
                    )

                    st.subheader("Fused Dataset")

                    st.dataframe(
                        df,
                        use_container_width=True
                    )

                    st.download_button(
                        "Download Fused Dataset",
                        data=df.to_csv(
                            index=False
                        ).encode("utf-8"),
                        file_name="fused_website_dataset.csv",
                        mime="text/csv"
                    )

                    st.success(
                        f"Data fusion completed for {len(df)} rows."
                    )

        except Exception as error:
            st.error(
                f"Unable to process the CSV file: {error}"
            )


# ==================================================
# MODULE 6: STATISTICS
# ==================================================

elif page == "Statistics":

    st.header("📊 " + t["statistics"])

    if not st.session_state.scan_history:
        st.info("Scan websites to generate statistics.")

    else:
        history_df = pd.DataFrame(
            st.session_state.scan_history
        )

        total_scans = len(history_df)

        suspicious_count = (
            history_df["Status"]
            == "Potentially Fake / Suspicious"
        ).sum()

        no_warning_count = (
            history_df["Status"]
            == "No obvious warning signs"
        ).sum()

        average_risk = history_df["Risk Score"].mean()

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Scans", total_scans)
        col2.metric(
            "Suspicious Results",
            int(suspicious_count)
        )
        col3.metric(
            "No Warning Signs",
            int(no_warning_count)
        )
        col4.metric(
            "Average Risk Score",
            round(average_risk, 2)
        )

        chart_df = pd.DataFrame({
            "Category": [
                "Potentially Fake / Suspicious",
                "No obvious warning signs"
            ],
            "Count": [
                int(suspicious_count),
                int(no_warning_count)
            ]
        })

        st.subheader("Website Detection Distribution")

        fig = px.pie(
            chart_df,
            names="Category",
            values="Count",
            title="Scan Result Distribution",
            hole=0.35,
            color="Category",
            color_discrete_map={
                "Potentially Fake / Suspicious": "#e53935",
                "No obvious warning signs": "#0b6fd6"
            }
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.subheader("Risk Score Distribution")

        risk_fig = px.histogram(
            history_df,
            x="Risk Score",
            nbins=10,
            title="Risk Scores Across Scanned Websites",
            color_discrete_sequence=["#0b6fd6"]
        )

        st.plotly_chart(
            risk_fig,
            use_container_width=True
        )

        st.download_button(
            "Download Scan Statistics",
            data=history_df.to_csv(
                index=False
            ).encode("utf-8"),
            file_name="scan_statistics.csv",
            mime="text/csv"
        )


# ==================================================
# MODULE 7: SCAN HISTORY
# ==================================================

elif page == "Scan History":

    st.header("📜 " + t["history"])

    if not st.session_state.scan_history:
        st.info(t["empty"])

    else:
        history_df = pd.DataFrame(
            st.session_state.scan_history
        )
        

        st.dataframe(
            history_df,
            use_container_width=True
        )

        st.download_button(
            "Download Scan History",
            data=history_df.to_csv(
                index=False
            ).encode("utf-8"),
            file_name="website_scan_history.csv",
            mime="text/csv"
        )

        if st.button("Clear Scan History"):
            st.session_state.scan_history = []
            st.session_state.notifications = []
            st.rerun()


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.caption(
    "Fake Website Detection System | MCA Project | "
    "Educational cybersecurity tool"
)