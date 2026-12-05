import hashlib
import html
import os
from urllib.parse import quote

import requests
import streamlit as st

# ---------------------------------------------------------------------
# MediPredict AI — Streamlit frontend (upload-first layout)
# Keeps the existing FastAPI upload and AI explanation endpoints.
# ---------------------------------------------------------------------

API_URL = os.getenv("MEDIPREDICT_API_URL", "http://medipredict-api:8000").rstrip("/")
MAX_UPLOAD_MB = 15
ALLOWED_TYPES = ["pdf", "jpg", "jpeg", "png"]

st.set_page_config(
    page_title="MediPredict AI | Understand Your Lab Reports",
    page_icon="🩺",
    layout="centered",
    initial_sidebar_state="collapsed",
)

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
:root{
  --ink:#0f172a; --muted:#64748b; --blue:#2563eb; --blue-dark:#1d4ed8; --blue-soft:#eaf1ff;
  --navy:#0f1b33; --line:#e4eaf2; --bg:#f3f6fb; --green:#0f9d74;
  --shadow:0 12px 34px rgba(15,23,42,.07); --shadow-lg:0 22px 56px rgba(37,99,235,.13);
}
html{scroll-behavior:smooth}
body,.stApp,[data-testid="stAppViewContainer"]{
  background:radial-gradient(900px 420px at 50% -80px,#dfeaff 0%,rgba(223,234,255,0) 70%),var(--bg)!important;
  color:var(--ink);font-family:'Plus Jakarta Sans',sans-serif}
[data-testid="stHeader"],[data-testid="stToolbar"],#MainMenu,footer{display:none!important}
.block-container{max-width:900px!important;padding:.8rem 1.2rem 3rem!important}
h1,h2,h3,h4,p,div,span,label,button,summary,small{font-family:'Plus Jakarta Sans',sans-serif}
a{color:var(--blue)}

/* navbar */
.mp-nav{position:sticky;top:.5rem;z-index:999;display:flex;align-items:center;justify-content:space-between;gap:1rem;
  padding:.7rem 1rem .7rem 1.1rem;margin-bottom:2rem;background:rgba(255,255,255,.94);border:1px solid var(--line);
  border-radius:999px;box-shadow:var(--shadow);backdrop-filter:blur(14px)}
.mp-brand{display:flex;align-items:center;gap:.6rem;font-weight:800;font-size:1.12rem;letter-spacing:-.03em;color:var(--ink)}
.mp-logo{width:34px;height:34px;display:flex;align-items:center;justify-content:center;border-radius:11px 11px 11px 4px;
  color:#fff;font-weight:800;background:linear-gradient(135deg,#38b6f5,#2563eb)}
.mp-brand em{font-style:normal;color:var(--blue)}
.mp-links{display:flex;align-items:center;gap:1.3rem}
.mp-links a{color:#52627a;text-decoration:none;font-size:.88rem;font-weight:600}
.mp-links a:hover{color:var(--blue)}
.mp-links a.mp-pill-cta{color:#fff;background:var(--navy);padding:.55rem 1rem;border-radius:999px}
.mp-links a.mp-pill-cta:hover{color:#fff;background:#1c2c4d}

/* hero */
.mp-hero{text-align:center;padding:1rem 0 1.6rem}
.mp-badge{display:inline-flex;align-items:center;gap:.4rem;padding:.42rem .9rem;border-radius:999px;background:var(--blue-soft);
  border:1px solid #cddcfb;color:#2250b8;font-size:.78rem;font-weight:700}
.mp-hero h1{margin:1rem auto .8rem;max-width:720px;font-size:clamp(2.1rem,6.4vw,3.6rem);line-height:1.1;font-weight:800;
  letter-spacing:-.05em;color:var(--ink)}
.mp-hero h1 span{background:linear-gradient(90deg,#2563eb,#38a9f2);-webkit-background-clip:text;background-clip:text;color:transparent}
.mp-hero p{max-width:560px;margin:0 auto;color:var(--muted);font-size:1.04rem;line-height:1.7}
.mp-chips{display:flex;flex-wrap:wrap;justify-content:center;gap:.5rem;margin-top:1.1rem}
.mp-chip{padding:.42rem .8rem;border-radius:999px;background:#fff;border:1px solid var(--line);color:#4b5d75;font-size:.8rem;font-weight:600}

/* stepper */
.mp-stepper{display:flex;align-items:center;justify-content:center;gap:.4rem;margin:.4rem 0 1rem;flex-wrap:wrap}
.mp-st{display:flex;align-items:center;gap:.5rem;padding:.4rem .8rem .4rem .45rem;border-radius:999px;background:#fff;
  border:1px solid var(--line);color:#8493a8;font-size:.82rem;font-weight:700}
.mp-st i{font-style:normal;width:24px;height:24px;border-radius:50%;display:flex;align-items:center;justify-content:center;
  background:#eef2f8;color:#8493a8;font-size:.75rem}
.mp-st.active{color:var(--blue-dark);border-color:#bcd0fa;background:var(--blue-soft)}
.mp-st.active i{background:var(--blue);color:#fff}
.mp-st.done{color:var(--green);border-color:#bfe9dc;background:#effaf6}
.mp-st.done i{background:var(--green);color:#fff}
.mp-line{width:22px;height:2px;background:var(--line);border-radius:2px}

/* upload card = Streamlit bordered container */
[data-testid="stVerticalBlockBorderWrapper"]{border:1px solid var(--line)!important;border-radius:28px!important;
  background:#fff;box-shadow:var(--shadow-lg);padding:.9rem .9rem 1rem}
.mp-card-title{font-size:1.25rem;font-weight:800;letter-spacing:-.03em;margin:.1rem 0 .15rem}
.mp-card-sub{color:var(--muted);font-size:.88rem;margin-bottom:.8rem}
/* Streamlit file uploader — normal, hover, pressed and keyboard-focus states */
[data-testid="stFileUploader"] section,
[data-testid="stFileUploaderDropzone"] {
    padding: 1.6rem 1rem !important;
    border: 2px dashed #b7cdf5 !important;
    border-radius: 20px !important;
    background: #f6f9ff !important;
    transition: background .2s ease, border-color .2s ease, box-shadow .2s ease !important;
}

/* Dropzone hover */
[data-testid="stFileUploader"] section:hover,
[data-testid="stFileUploaderDropzone"]:hover {
    border-color: #2563eb !important;
    background: #eaf2ff !important;
    box-shadow: 0 0 0 3px rgba(37, 99, 235, .10) !important;
}

/* Upload icon */
[data-testid="stFileUploaderDropzone"] svg,
[data-testid="stFileUploaderDropzone"] [data-testid="stIconMaterial"] {
    color: #2563eb !important;
    fill: #2563eb !important;
}

/* Drop instructions: keep text dark and distinct from the icon */
[data-testid="stFileUploaderDropzoneInstructions"],
[data-testid="stFileUploaderDropzoneInstructions"] *,
[data-testid="stFileUploader"] section small {
    color: #334155 !important;
}

/* Browse files button */
[data-testid="stFileUploaderDropzone"] button {
    color: #ffffff !important;
    background: #2563eb !important;
    border: 1px solid #2563eb !important;
    border-radius: 999px !important;
    font-weight: 700 !important;
    transition: background .2s ease, border-color .2s ease,
                transform .2s ease, box-shadow .2s ease !important;
}

[data-testid="stFileUploaderDropzone"] button:hover {
    color: #ffffff !important;
    background: #1d4ed8 !important;
    border-color: #1d4ed8 !important;
    transform: translateY(-1px);
    box-shadow: 0 5px 14px rgba(37, 99, 235, .25) !important;
}

[data-testid="stFileUploaderDropzone"] button:active {
    background: #1e40af !important;
    border-color: #1e40af !important;
    transform: scale(.97);
}

[data-testid="stFileUploaderDropzone"] button:focus-visible,
[data-testid="stFileUploaderDropzone"]:focus-within {
    outline: 3px solid #93c5fd !important;
    outline-offset: 3px !important;
}

[data-testid="stFileUploaderDropzoneInstructions"] small {
    display: none !important;
}
.mp-pills{display:flex;flex-wrap:wrap;gap:.45rem;margin:.8rem 0}
.mp-pill{padding:.38rem .75rem;border-radius:999px;background:#f1f5fb;border:1px solid var(--line);color:#4b5d75;font-size:.78rem;font-weight:600}
.mp-pill.ok{background:#effaf6;border-color:#bfe9dc;color:#0b7a5a}

/* buttons */
[data-testid="stButton"] button{min-height:3rem;border-radius:999px;font-weight:700;border:1px solid var(--line);transition:all .18s ease}
[data-testid="stButton"] button[kind="primary"]{color:#fff;border-color:transparent;background:linear-gradient(135deg,#3b82f6,#2563eb);
  box-shadow:0 10px 22px rgba(37,99,235,.25)}
[data-testid="stButton"] button[kind="primary"]:hover{transform:translateY(-1px);background:linear-gradient(135deg,#2f74ec,#1d4ed8)}
[data-testid="stButton"] button:focus-visible{outline:3px solid #9cc0ff;outline-offset:2px}
[data-testid="stMetric"]{padding:1rem 1.1rem;border:1px solid var(--line);border-radius:20px;background:#fff}
[data-testid="stAlert"]{border-radius:16px}
[data-testid="stExpander"]{border:1px solid var(--line)!important;border-radius:18px!important;background:#fff;margin-bottom:.6rem}
[data-testid="stExpander"] summary{font-weight:600}

/* sections */
.mp-sec{text-align:center;padding:3rem 0 1.2rem;scroll-margin-top:5.5rem}
.mp-sec h2{margin:.8rem 0 .4rem;font-size:clamp(1.6rem,4.5vw,2.3rem);font-weight:800;letter-spacing:-.04em;line-height:1.2}
.mp-sec p{max-width:560px;margin:0 auto;color:var(--muted);line-height:1.7}
.mp-grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:.9rem}
.mp-feat{padding:1.3rem;border-radius:22px;background:#fff;border:1px solid var(--line);box-shadow:0 6px 18px rgba(15,23,42,.04);
  transition:transform .2s ease,box-shadow .2s ease}
.mp-feat:hover{transform:translateY(-3px);box-shadow:var(--shadow)}
.mp-ico{width:48px;height:48px;display:flex;align-items:center;justify-content:center;border-radius:15px;background:var(--blue-soft);font-size:1.4rem}
.mp-feat h3{margin:.9rem 0 .3rem;font-size:1.02rem;font-weight:800;letter-spacing:-.02em}
.mp-feat p{margin:0;color:#68798d;font-size:.9rem;line-height:1.6}
.mp-how{position:relative;padding:1.3rem;border-radius:22px;background:#fff;border:1px solid var(--line)}
.mp-num{width:34px;height:34px;display:flex;align-items:center;justify-content:center;border-radius:11px;background:var(--navy);color:#fff;font-weight:800;font-size:.9rem}
.mp-how h3{margin:.8rem 0 .3rem;font-size:1.02rem;font-weight:800}
.mp-how p{margin:0;color:#68798d;font-size:.9rem;line-height:1.6}

/* results */
.mp-result-head{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:.7rem;padding:1rem 1.2rem;
  margin:1rem 0;border:1px solid #cfe3f7;border-radius:20px;background:linear-gradient(120deg,#f1f8ff,#fff)}
.mp-result-head small{display:block;color:#718196;font-weight:700;text-transform:uppercase;letter-spacing:.08em;font-size:.7rem}
.mp-result-head b{display:block;margin-top:.15rem;font-size:1rem}
.mp-disclaimer{padding:1rem 1.1rem;margin:1rem 0;border:1px solid var(--line);border-radius:18px;background:#f8fafd;color:#62758a;font-size:.82rem;line-height:1.65}
.mp-notice{display:flex;align-items:center;justify-content:center;gap:.5rem;margin:1rem auto 0;padding:.65rem 1.1rem;width:fit-content;
  max-width:100%;border-radius:999px;background:#fff;border:1px solid var(--line);color:#475569;font-size:.84rem;font-weight:500}

/* footer */
.mp-footer{margin-top:3rem;padding:1.8rem 1.3rem;border-radius:28px;background:var(--navy);text-align:center;color:#cbd5e6}
.mp-footer .mp-brand{justify-content:center;color:#fff}
.mp-footer p{margin:.6rem auto 0;max-width:620px;font-size:.8rem;line-height:1.7;color:#9fb0c8}

@media(max-width:760px){
  .block-container{padding:.7rem .8rem 2.5rem!important}
  .mp-grid3{grid-template-columns:1fr}
  .mp-links a:not(.mp-pill-cta){display:none}
  .mp-nav{margin-bottom:1.4rem}
  .mp-line{display:none}
}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}*{transition:none!important}}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# Session state
for key, value in {
    "uploaded_filename": None,
    "ai_result": None,
    "uploader_version": 0,
    "selected_file_fingerprint": None,
}.items():
    if key not in st.session_state:
        st.session_state[key] = value


def stepper_html() -> str:
    """Progress indicator: Upload -> Analyze -> Explanation."""
    if st.session_state.ai_result:
        current = 3
    elif st.session_state.uploaded_filename:
        current = 2
    else:
        current = 1
    labels = ["Upload report", "Generate analysis", "Read explanation"]
    parts = []
    for index, label in enumerate(labels, start=1):
        state = "done" if index < current or (index == 3 and current == 3) else ("active" if index == current else "")
        mark = "✓" if state == "done" else str(index)
        parts.append(f'<div class="mp-st {state}"><i>{mark}</i>{label}</div>')
        if index < len(labels):
            parts.append('<div class="mp-line"></div>')
    return f'<div class="mp-stepper">{"".join(parts)}</div>'


# Navbar
st.markdown(
    '<nav class="mp-nav"><div class="mp-brand"><span class="mp-logo">M</span><span>MediPredict <em>AI</em></span></div>'
    '<div class="mp-links"><a href="#features">Features</a><a href="#how-it-works">How it works</a>'
    '<a href="#faq">FAQ</a><a class="mp-pill-cta" href="#upload-report">Upload report</a></div></nav>',
    unsafe_allow_html=True,
)

# Hero (compact, so the upload box sits right below it)
st.markdown(
    '<section class="mp-hero"><span class="mp-badge">✦ AI-assisted lab report analysis</span>'
    '<h1>Understand your lab reports, <span>with more clarity.</span></h1>'
    '<p>Upload a report to get an easy-to-read explanation of your values, compared with the '
    'reference ranges printed on the report itself.</p>'
    '<div class="mp-chips"><span class="mp-chip">📄 PDF &amp; image reports</span>'
    '<span class="mp-chip">🧪 Report-specific ranges</span><span class="mp-chip">🤖 Plain-English summary</span></div>'
    '</section>',
    unsafe_allow_html=True,
)

# Upload (first interactive element on the page)
st.markdown('<div id="upload-report" style="scroll-margin-top:5.5rem"></div>', unsafe_allow_html=True)
stepper_slot = st.empty()

with st.container(border=True):
    st.markdown(
        '<div class="mp-card-title">Upload your laboratory report</div>'
        f'<div class="mp-card-sub">PDF, JPG, JPEG or PNG · up to {MAX_UPLOAD_MB} MB · '
        'use synthetic or non-identifiable files while testing</div>',
        unsafe_allow_html=True,
    )
    uploaded_file = st.file_uploader(
        "Drop your report here or browse files",
        type=ALLOWED_TYPES,
        key=f"report_uploader_{st.session_state.uploader_version}",
        label_visibility="collapsed",
    )

    if uploaded_file is not None:
        file_bytes = uploaded_file.getvalue()
        file_fingerprint = hashlib.sha256(file_bytes).hexdigest()

        # Clear an old analysis if a different file is selected.
        if file_fingerprint != st.session_state.selected_file_fingerprint:
            st.session_state.selected_file_fingerprint = file_fingerprint
            st.session_state.uploaded_filename = None
            st.session_state.ai_result = None

        already_uploaded = st.session_state.uploaded_filename is not None
        st.markdown(
            f'<div class="mp-pills"><span class="mp-pill">📄 {html.escape(uploaded_file.name)}</span>'
            f'<span class="mp-pill">{uploaded_file.size / 1024:.1f} KB</span>'
            f'<span class="mp-pill {"ok" if already_uploaded else ""}">'
            f'{"✓ Uploaded" if already_uploaded else "Ready to upload"}</span></div>',
            unsafe_allow_html=True,
        )

        if uploaded_file.size > MAX_UPLOAD_MB * 1024 * 1024:
            st.error(f"File is larger than {MAX_UPLOAD_MB} MB. Please choose a smaller file.")
        elif not already_uploaded and st.button("Upload report", type="primary", use_container_width=True):
            try:
                files = {
                    "file": (
                        uploaded_file.name,
                        file_bytes,
                        uploaded_file.type or "application/octet-stream",
                    )
                }
                with st.spinner("Uploading your report..."):
                    response = requests.post(f"{API_URL}/upload-report", files=files, timeout=60)

                if response.status_code == 200:
                    response_data = response.json()
                    st.session_state.uploaded_filename = response_data.get("filename", uploaded_file.name)
                    st.session_state.ai_result = None
                    st.success("Report uploaded successfully. Now generate its explanation.")
                elif response.status_code == 409:
                    st.warning(
                        "A file with this name already exists on the backend. "
                        "Rename the file and upload it again."
                    )
                else:
                    st.error(f"Upload failed ({response.status_code}): {response.text}")
            except requests.exceptions.RequestException as error:
                st.error(f"Could not connect to the FastAPI backend at {API_URL}. Details: {error}")

    # Step 2 lives inside the same card, so the whole flow stays above the fold.
    if st.session_state.uploaded_filename:
        st.markdown(
            f'<div class="mp-result-head"><div><small>Uploaded report</small>'
            f'<b>{html.escape(st.session_state.uploaded_filename)}</b></div>'
            f'<span class="mp-pill ok">Ready for analysis</span></div>',
            unsafe_allow_html=True,
        )
        if st.button("Generate AI explanation", type="primary", use_container_width=True):
            try:
                filename = quote(st.session_state.uploaded_filename, safe="")

                # Step 1: Extract parameters and save them to the database.
                with st.spinner("Step 1/3: Extracting and saving parameters..."):
                    extraction_response = requests.post(
                        f"{API_URL}/extract-parameters/{filename}",
                        timeout=180,
                    )

                if extraction_response.status_code != 200:
                    st.session_state.ai_result = None
                    st.error(
                        f"Parameter extraction failed ({extraction_response.status_code}): "
                        f"{extraction_response.text}"
                    )
                else:
                    extraction_data = extraction_response.json()
                    st.success(
                        f"Extracted and saved "
                        f"{extraction_data.get('saved_parameters', 0)} parameters."
                    )

                    # Step 2: Validate the extracted parameters.
                    with st.spinner("Step 2/3: Validating parameters..."):
                        validation_response = requests.post(
                            f"{API_URL}/validate-report/{filename}",
                            timeout=180,
                        )

                    if validation_response.status_code != 200:
                        st.session_state.ai_result = None
                        st.error(
                            f"Validation failed ({validation_response.status_code}): "
                            f"{validation_response.text}"
                        )
                    else:
                        validation_data = validation_response.json()
                        st.success(
                            f"Validation complete: "
                            f"{validation_data.get('passed', 0)} passed, "
                            f"{validation_data.get('review_required', 0)} require review."
                        )

                        # Step 3: Generate the AI explanation only after validation.
                        with st.spinner("Step 3/3: Generating AI explanation..."):
                            ai_response = requests.post(
                                f"{API_URL}/ai-explanation/{filename}",
                                timeout=180,
                            )

                        if ai_response.status_code == 200:
                            st.session_state.ai_result = ai_response.json()
                            st.success("AI explanation generated successfully.")
                        else:
                            st.session_state.ai_result = None
                            st.error(
                                f"AI processing failed ({ai_response.status_code}): "
                                f"{ai_response.text}"
                            )

            except requests.exceptions.RequestException as error:
                st.session_state.ai_result = None
                st.error(f"Could not connect to the FastAPI backend: {error}")

# Fill the stepper after all state changes for this run are done.
stepper_slot.markdown(stepper_html(), unsafe_allow_html=True)
st.markdown(
    '<div class="mp-notice">🛡️ Informational only — not a substitute for professional medical evaluation</div>',
    unsafe_allow_html=True,
)

# Results (directly under the upload card)
if st.session_state.ai_result:
    result = st.session_state.ai_result
    st.markdown(
        '<section class="mp-sec" style="padding-bottom:.8rem"><span class="mp-badge">📋 Your analysis</span>'
        '<h2>Report explanation</h2></section>',
        unsafe_allow_html=True,
    )

    metric_column, status_column = st.columns([1, 2], gap="medium")
    with metric_column:
        st.metric("Parameters analyzed", result.get("total_parameters", 0))
    with status_column:
        safety_status = str(result.get("safety_status", "Not available"))
        if safety_status.upper() == "PASSED":
            st.success(f"Configured software safety screening: {safety_status}")
        else:
            st.warning(f"Safety screening: {safety_status}")

    with st.container(border=True):
        st.markdown("### AI-generated explanation")
        st.markdown(result.get("explanation", "No explanation was returned."))

    knowledge_items = result.get("retrieved_knowledge", [])
    with st.expander(f"View retrieved educational guidance ({len(knowledge_items)} items)"):
        if knowledge_items:
            for entry in knowledge_items:
                st.markdown(f"**{entry.get('topic', 'Educational guidance')}**")
                st.write(entry.get("content", ""))
                if entry.get("source"):
                    st.caption(f"Source: {entry['source']}")
                st.divider()
        else:
            st.caption("No educational guidance was returned for this analysis.")

    disclaimer = result.get(
        "disclaimer",
        "This explanation is informational only and is not a medical diagnosis or treatment recommendation.",
    )
    st.markdown(f'<div class="mp-disclaimer">{html.escape(disclaimer)}</div>', unsafe_allow_html=True)

    if st.button("Start a new report", use_container_width=True):
        st.session_state.uploaded_filename = None
        st.session_state.ai_result = None
        st.session_state.selected_file_fingerprint = None
        st.session_state.uploader_version += 1
        st.rerun()

# Features
features = [
    ("📄", "Report extraction", "Reads supported PDF and image reports using document extraction and OCR."),
    ("✅", "Parameter validation", "Runs configured software checks on extracted values and reference intervals."),
    ("🤖", "AI explanations", "Generates an English explanation from validated report data and educational context."),
]
features_html = "".join(
    f'<div class="mp-feat"><div class="mp-ico">{i}</div><h3>{t}</h3><p>{b}</p></div>' for i, t, b in features
)
st.markdown(
    '<section class="mp-sec" id="features"><span class="mp-badge">⭐ Features</span>'
    '<h2>A clearer way to read laboratory results</h2>'
    '<p>Document extraction, parameter checks and AI-generated explanations in one straightforward workflow.</p></section>'
    f'<div class="mp-grid3">{features_html}</div>',
    unsafe_allow_html=True,
)

# How it works
workflow = [
    ("1", "Upload your report", "Choose a PDF, JPG, JPEG or PNG file up to 15 MB."),
    ("2", "Extract and validate", "The backend extracts laboratory values and runs configured validation checks."),
    ("3", "Read your explanation", "Review the AI-generated explanation and retrieved educational guidance."),
]
workflow_html = "".join(
    f'<div class="mp-how"><div class="mp-num">{n}</div><h3>{t}</h3><p>{b}</p></div>' for n, t, b in workflow
)
st.markdown(
    '<section class="mp-sec" id="how-it-works"><span class="mp-badge">⚙️ How it works</span>'
    '<h2>Three steps to an explanation</h2>'
    '<p>From uploaded report to an informational summary.</p></section>'
    f'<div class="mp-grid3">{workflow_html}</div>',
    unsafe_allow_html=True,
)

# FAQ
st.markdown(
    '<section class="mp-sec" id="faq" style="padding-bottom:1.4rem"><span class="mp-badge">❓ Help &amp; FAQ</span>'
    '<h2>Frequently asked questions</h2><p>A few things to know before using the analyzer.</p></section>',
    unsafe_allow_html=True,
)
faq_items = [
    (
        "Is it safe to upload my laboratory report?",
        "This is a development project. For testing, use synthetic or non-identifiable reports only. "
        "Do not upload real patient records or sensitive personal information.",
    ),
    (
        "Will MediPredict AI give me a medical diagnosis?",
        "No. It provides informational explanations and comparisons with the reference intervals printed "
        "on the report. It does not diagnose conditions or recommend treatment.",
    ),
    (
        "What types of reports can I upload?",
        "The current upload interface accepts PDF, JPG, JPEG, and PNG files up to 15 MB. "
        "Extraction quality depends on document clarity and layout.",
    ),
    (
        "Will it explain medical terms in simple language?",
        "The AI endpoint is instructed to provide a clear English explanation based on extracted, "
        "validated report data and general project educational guidance.",
    ),
    (
        "What if my report is handwritten or blurry?",
        "OCR may not read unclear or handwritten text reliably. Always review extracted values against "
        "the original report. Ambiguous values should be manually checked.",
    ),
    (
        "Does an out-of-range value mean I have a disease?",
        "No. A value outside a laboratory reference interval does not by itself establish a diagnosis. "
        "A qualified healthcare professional should interpret results in the full clinical context.",
    ),
]
for question, answer in faq_items:
    with st.expander(question):
        st.write(answer)

# Footer
st.markdown(
    '<footer class="mp-footer"><div class="mp-brand"><span class="mp-logo">M</span><span>MediPredict <em>AI</em></span></div>'
    '<p>Intelligent Healthcare Analysis Platform — clearer explanations from laboratory report data.</p>'
    '<p>MediPredict AI is a software project for informational purposes only. It does not provide diagnosis '
    'or treatment recommendations. Always consult a qualified healthcare professional for medical interpretation.</p>'
    '<p>© MediPredict AI · Educational project</p></footer>',
    unsafe_allow_html=True,
)
