PAGE_CONFIG = {
    "page_title": "Professional Concours Quiz Generator",
    "page_icon": "🎓",
    "layout": "wide",
    "initial_sidebar_state": "expanded",
}

APP_TITLE_HTML = (
    '<p class="main-header">🎓 Professional Concours Quiz Generator</p>'
)
APP_SUBTITLE_HTML = (
    '<p class="sub-header">Upload your exam syllabus and generate '
    "professional-level questions in any domain</p>"
)

CUSTOM_CSS = """
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .topic-tag {
        display: inline-block;
        padding: 0.3rem 0.8rem;
        margin: 0.2rem;
        background-color: #e3f2fd;
        border-radius: 15px;
        font-size: 0.9rem;
    }
    .stProgress > div > div > div > div {
        background-color: #1f77b4;
    }
</style>
"""

GROQ_MODEL = "llama-3.3-70b-versatile"

DIFFICULTY_OPTIONS = ["Beginner", "Intermediate", "Advanced", "Expert"]
LANGUAGE_OPTIONS = ["English", "French", "Arabic", "Spanish", "German"]
QUESTION_TYPE_OPTIONS = ["Multiple Choice (QCM)", "True/False", "Mixed"]

TAB_TITLES = ["📤 Upload & Extract Topics", "🎯 Generate Quiz", "📊 Results"]

FOOTER_HTML = """
<div style='text-align: center; color: #666;'>
    <p><strong>Professional Concours Quiz Generator</strong></p>
    <p>Mohammed EL Hassani</p>
    <p style='font-size: 0.9rem;'>
        Get your free API key at
        <a href='https://console.groq.com' target='_blank'>console.groq.com</a>
    </p>
</div>
"""
