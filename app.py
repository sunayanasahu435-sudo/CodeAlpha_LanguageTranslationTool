import streamlit as st
import requests

# --------------------------------
# PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="LinguaAI - Language Translator",
    page_icon="🌍",
    layout="wide"
)

# --------------------------------
# CUSTOM CSS
# --------------------------------

st.markdown("""
<style>

.stApp {
    background: linear-gradient(135deg, #101827, #172554, #312e81);
    color: white;
}

.main-title {
    text-align: center;
    font-size: 48px;
    font-weight: 800;
    color: #ffffff;
    padding-top: 20px;
}

.subtitle {
    text-align: center;
    font-size: 17px;
    color: #cbd5e1;
    margin-bottom: 30px;
}

div[data-testid="stTextArea"] textarea {
    background-color: #ffffff;
    color: #111827;
    border-radius: 12px;
    font-size: 16px;
}

div[data-testid="stSelectbox"] {
    color: white;
}

.stButton button {
    width: 100%;
    border-radius: 12px;
    height: 48px;
    font-weight: bold;
    background: linear-gradient(90deg, #6366f1, #8b5cf6);
    color: white;
    border: none;
}

.stButton button:hover {
    background: linear-gradient(90deg, #4f46e5, #7c3aed);
    color: white;
}

.footer {
    text-align: center;
    color: #cbd5e1;
    padding: 30px;
    font-size: 14px;
}

</style>
""", unsafe_allow_html=True)

# --------------------------------
# LANGUAGE DATABASE
# --------------------------------

languages = {
    "English": "en",
    "Hindi": "hi",
    "Odia": "or",
    "Bengali": "bn",
    "Tamil": "ta",
    "Telugu": "te",
    "Kannada": "kn",
    "Malayalam": "ml",
    "Marathi": "mr",
    "Gujarati": "gu",
    "Punjabi": "pa",
    "Urdu": "ur",
    "Nepali": "ne",
    "French": "fr",
    "German": "de",
    "Spanish": "es",
    "Italian": "it",
    "Portuguese": "pt",
    "Japanese": "ja",
    "Chinese": "zh-CN",
    "Arabic": "ar",
    "Russian": "ru",
    "Korean": "ko",
    "Turkish": "tr"
}

# --------------------------------
# TRANSLATION FUNCTION
# --------------------------------

def translate_text(text, source, target):

    url = "https://api.mymemory.translated.net/get"

    params = {
        "q": text,
        "langpair": f"{source}|{target}"
    }

    response = requests.get(
        url,
        params=params,
        timeout=20
    )

    response.raise_for_status()

    data = response.json()

    if data.get("responseStatus") != 200:
        raise ValueError(
            data.get("responseDetails", "Translation service error.")
        )

    translated = data.get("responseData", {}).get(
        "translatedText", ""
    )

    if not translated:
        raise ValueError("No translation was returned.")

    if "MYMEMORY WARNING" in translated.upper():
        raise ValueError(
            "The free translation limit has been reached. "
            "Please try again later."
        )

    return translated


# --------------------------------
# APPLICATION HEADER
# --------------------------------

st.markdown(
    '<div class="main-title">🌍 LinguaAI Translator</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Break language barriers with intelligent translation.'
    '</div>',
    unsafe_allow_html=True
)

st.divider()

# --------------------------------
# LANGUAGE SELECTION
# --------------------------------

if "source_language" not in st.session_state:
    st.session_state.source_language = "English"

if "target_language" not in st.session_state:
    st.session_state.target_language = "Hindi"

if "translated_text" not in st.session_state:
    st.session_state.translated_text = ""

if "last_input" not in st.session_state:
    st.session_state.last_input = ""

if "last_source" not in st.session_state:
    st.session_state.last_source = ""

if "last_target" not in st.session_state:
    st.session_state.last_target = ""

st.subheader("🌐 Choose Languages")

col1, col2, col3 = st.columns([5, 1, 5])

with col1:
    source = st.selectbox(
        "Translate From",
        list(languages.keys()),
        key="source_language"
    )

with col2:
    st.write("")
    st.write("")
    if st.button("🔄 Swap"):
        old_source = st.session_state.source_language
        old_target = st.session_state.target_language

        st.session_state.source_language = old_target
        st.session_state.target_language = old_source

        st.rerun()

with col3:
    target = st.selectbox(
        "Translate To",
        list(languages.keys()),
        key="target_language"
    )

st.divider()

# --------------------------------
# TEXT INPUT
# --------------------------------

st.subheader("✍️ Enter Your Text")

user_text = st.text_area(
    "Your text",
    placeholder="Type or paste your text here...",
    height=180,
    max_chars=500,
    label_visibility="collapsed"
)

st.caption(f"Characters: {len(user_text)} / 500")

# --------------------------------
# TRANSLATION BUTTON
# --------------------------------

if st.button("✨ Translate Now"):

    if not user_text.strip():
        st.warning("Please enter some text to translate.")

    elif source == target:
        st.warning("Please select two different languages.")

    else:

        try:

            with st.spinner("Translating your text... 🌍"):

                result = translate_text(
                    user_text,
                    languages[source],
                    languages[target]
                )

                st.session_state.translated_text = result
                st.session_state.last_input = user_text
                st.session_state.last_source = source
                st.session_state.last_target = target

            st.success("Translation completed successfully! 🎉")

        except requests.exceptions.Timeout:
            st.error(
                "The translation service took too long. "
                "Please try again."
            )

        except requests.exceptions.RequestException:
            st.error(
                "Unable to connect to the translation service. "
                "Check your internet connection."
            )

        except Exception as e:
            st.error(f"Translation error: {e}")

# --------------------------------
# TRANSLATED OUTPUT
# --------------------------------

if st.session_state.translated_text:

    st.divider()

    st.subheader("📄 Translation Result")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(f"**Original Text ({st.session_state.last_source})**")

        st.text_area(
            "Original",
            value=st.session_state.last_input,
            height=180,
            disabled=True,
            key="original_output",
            label_visibility="collapsed"
        )

    with col2:
        st.markdown(f"**Translated Text ({st.session_state.last_target})**")

        st.text_area(
            "Translated",
            value=st.session_state.translated_text,
            height=180,
            disabled=True,
            key="translated_output",
            label_visibility="collapsed"
        )

        st.code(
            st.session_state.translated_text,
            language=None
        )

# --------------------------------
# FOOTER
# --------------------------------

st.divider()

st.markdown("""
<div class="footer">
    🌍 LinguaAI Translator |
    Built with Python and Streamlit
    <br><br>
    Breaking language barriers, one translation at a time.
</div>
""", unsafe_allow_html=True)