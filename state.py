import streamlit as st


SESSION_DEFAULTS = {
    "quiz_generated": False,
    "user_answers": {},
    "quiz_submitted": False,
    "topics_extracted": [],
    "selected_topics": [],
}


def init_session_state():
    for key, value in SESSION_DEFAULTS.items():
        if key not in st.session_state:
            st.session_state[key] = value


def reset_quiz_state():
    st.session_state.quiz_generated = False
    st.session_state.quiz_submitted = False
    st.session_state.user_answers = {}
    if "quiz_data" in st.session_state:
        del st.session_state.quiz_data
