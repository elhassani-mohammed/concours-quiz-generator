from datetime import datetime

import streamlit as st

from config import (
    APP_SUBTITLE_HTML,
    APP_TITLE_HTML,
    CUSTOM_CSS,
    DIFFICULTY_OPTIONS,
    FOOTER_HTML,
    LANGUAGE_OPTIONS,
    PAGE_CONFIG,
    QUESTION_TYPE_OPTIONS,
    TAB_TITLES,
)
from groq_service import extract_topics_and_domains, generate_professional_quiz
from pdf_utils import extract_text_from_pdf
from quiz_logic import (
    calculate_results,
    calculate_time_taken,
    get_domain_label,
    get_grade_feedback,
    get_question_options,
    normalize_selected_answer,
)
from state import init_session_state, reset_quiz_state


def render_sidebar():
    with st.sidebar:
        st.header("⚙️ Configuration")
        groq_api_key = st.text_input(
            "Groq API Key",
            type="password",
            help="Get your API key from console.groq.com",
        )

        st.markdown("---")
        st.subheader("📋 Quiz Settings")
        num_questions = st.slider(
            "Number of Questions",
            min_value=5,
            max_value=30,
            value=15,
            step=5,
        )
        difficulty = st.select_slider(
            "Difficulty Level",
            options=DIFFICULTY_OPTIONS,
            value="Intermediate",
        )
        question_language = st.selectbox("Language", LANGUAGE_OPTIONS)
        question_type = st.selectbox("Question Type", QUESTION_TYPE_OPTIONS)

        st.markdown("---")
        with st.expander("🔧 Advanced Settings"):
            include_explanations = st.checkbox("Include detailed explanations", value=True)
            st.checkbox("Randomize answer options", value=True)
            st.number_input(
                "Time limit per question (seconds)",
                min_value=10,
                max_value=300,
                value=60,
            )

        st.markdown("---")
        st.markdown("### 📖 Instructions")
        st.markdown(
            """
            1. Enter your Groq API key
            2. Upload exam syllabus/curriculum PDF
            3. Review and select topics
            4. Configure quiz settings
            5. Generate professional quiz
            6. Take the test and get results
            """
        )

        st.markdown("---")
        st.markdown("### 💡 Tip")
        st.info(
            "Upload a detailed syllabus or curriculum PDF for best results. "
            "The AI will identify all topics and generate questions based on "
            "professional standards."
        )

    return groq_api_key, num_questions, difficulty, question_language, question_type, include_explanations


def read_uploaded_pdf(uploaded_file):
    try:
        return extract_text_from_pdf(uploaded_file)
    except Exception as exc:
        st.error(f"❌ Error reading PDF: {exc}")
        return None


def render_topics_selection():
    if not st.session_state.topics_extracted:
        return

    st.markdown("---")
    st.header("📚 Extracted Academic Domains")

    if "exam_type" in st.session_state.topics_extracted:
        col1, col2 = st.columns(2)
        with col1:
            st.info(f"**Exam Type:** {st.session_state.topics_extracted.get('exam_type', 'N/A')}")
        with col2:
            st.info(f"**Level:** {st.session_state.topics_extracted.get('level', 'N/A')}")

    st.markdown("### Select domains for your quiz:")

    selected_domains = []
    for domain in st.session_state.topics_extracted.get("domains", []):
        with st.expander(f"🎯 {domain['name']}", expanded=True):
            include_domain = st.checkbox(
                f"Include {domain['name']} in quiz",
                value=True,
                key=f"domain_{domain['name']}",
            )

            if include_domain:
                st.markdown("**Topics:**")
                selected_topics = st.multiselect(
                    "Select specific topics:",
                    domain["topics"],
                    default=domain["topics"][:5],
                    key=f"topics_{domain['name']}",
                )
                if selected_topics:
                    selected_domains.append(
                        {"name": domain["name"], "topics": selected_topics}
                    )

    if selected_domains:
        st.session_state.selected_topics = selected_domains
        topic_count = sum(len(domain["topics"]) for domain in selected_domains)
        st.success(
            f"✅ Selected {len(selected_domains)} domains with {topic_count} topics"
        )


def render_upload_tab(groq_api_key: str):
    st.header("Step 1: Upload Exam Syllabus")

    uploaded_file = st.file_uploader(
        "Upload PDF (Exam syllabus, curriculum, or study guide)",
        type=["pdf"],
        help="Upload a document containing the exam topics and domains",
    )

    if uploaded_file is None:
        return

    st.success(f"✅ File uploaded: {uploaded_file.name}")
    col1, col2 = st.columns([3, 1])

    with col1:
        with st.expander("📄 View PDF Content Preview"):
            pdf_text = read_uploaded_pdf(uploaded_file)
            if pdf_text:
                preview_text = f"{pdf_text[:2000]}..."
                st.text_area("Content Preview", preview_text, height=300, disabled=True)

    with col2:
        if st.button("🔍 Extract Topics", type="primary", use_container_width=True):
            if not groq_api_key:
                st.error("⚠️ Please enter your Groq API key in the sidebar!")
            else:
                with st.spinner("🤖 AI is analyzing the document and extracting topics..."):
                    pdf_text = read_uploaded_pdf(uploaded_file)
                    if pdf_text:
                        try:
                            st.session_state.topics_extracted = extract_topics_and_domains(
                                pdf_text,
                                groq_api_key,
                            )
                            st.success("✅ Topics extracted successfully!")
                            st.rerun()
                        except Exception as exc:
                            st.error(f"❌ Error extracting topics: {exc}")

    render_topics_selection()


def render_quiz_questions(quiz_data: dict, include_explanations: bool):
    answered = len(st.session_state.user_answers)
    total = len(quiz_data["questions"])
    progress = answered / total if total > 0 else 0
    st.progress(progress, text=f"Progress: {answered}/{total} questions answered")

    for index, question in enumerate(quiz_data["questions"]):
        with st.container():
            st.markdown(f"### Question {index + 1}")
            col1, col2 = st.columns([3, 1])
            with col1:
                st.markdown(
                    f"**Domain:** {question.get('domain', 'General')} | "
                    f"**Topic:** {question.get('topic', 'N/A')}"
                )
            with col2:
                st.markdown(f"**Points:** {question.get('points', 1)}")

            st.markdown(f"**{question['question']}**")

            if not st.session_state.quiz_submitted:
                answer = st.radio(
                    "Select your answer:",
                    get_question_options(question),
                    key=f"q_{index}",
                    index=None,
                )
                if answer:
                    st.session_state.user_answers[index] = normalize_selected_answer(
                        question,
                        answer,
                    )
            else:
                user_answer = st.session_state.user_answers.get(index, "Not answered")
                correct_answer = question["correct_answer"]

                if user_answer == correct_answer:
                    st.success(f"✅ **Correct!** Your answer: {user_answer}")
                elif user_answer == "Not answered":
                    st.warning(
                        f"⚠️ **Not answered** | Correct answer: {correct_answer}"
                    )
                else:
                    st.error(
                        f"❌ **Incorrect** | Your answer: {user_answer} | "
                        f"Correct answer: {correct_answer}"
                    )

                if include_explanations and "explanation" in question:
                    st.info(f"💡 **Explanation:** {question['explanation']}")

            st.markdown("---")


def render_generate_tab(
    groq_api_key: str,
    num_questions: int,
    difficulty: str,
    question_language: str,
    question_type: str,
    include_explanations: bool,
):
    st.header("Step 2: Generate Professional Quiz")

    if not st.session_state.selected_topics:
        st.warning("⚠️ Please upload a PDF and select topics first (Tab 1)")
        return

    st.markdown("### Selected Domains:")
    for domain in st.session_state.selected_topics:
        st.markdown(f"**{domain['name']}:** {', '.join(domain['topics'])}")

    st.markdown("---")

    if st.button("🎯 Generate Professional Quiz", type="primary", use_container_width=True):
        if not groq_api_key:
            st.error("⚠️ Please enter your Groq API key!")
        else:
            with st.spinner(
                "🤖 AI is generating professional-level questions... This may take 1-2 minutes."
            ):
                try:
                    st.session_state.quiz_data = generate_professional_quiz(
                        groq_api_key,
                        st.session_state.selected_topics,
                        num_questions,
                        difficulty,
                        question_language,
                        question_type,
                        include_explanations,
                    )
                    st.session_state.user_answers = {}
                    st.session_state.quiz_submitted = False
                    st.session_state.quiz_generated = True
                    st.session_state.start_time = datetime.now()
                    st.success("✅ Professional quiz generated successfully!")
                    st.rerun()
                except Exception as exc:
                    st.error(f"❌ Error generating quiz: {exc}")

    if not st.session_state.quiz_generated or "quiz_data" not in st.session_state:
        return

    quiz_data = st.session_state.quiz_data
    if "exam_info" in quiz_data:
        st.markdown("---")
        info = quiz_data["exam_info"]
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("📝 Total Questions", info.get("total_questions", num_questions))
        with col2:
            st.metric("⏱️ Estimated Time", f"{info.get('estimated_time_minutes', 'N/A')} min")
        with col3:
            st.metric("📊 Difficulty", info.get("difficulty", difficulty))

    st.markdown("---")
    st.header("📝 Quiz Questions")
    render_quiz_questions(quiz_data, include_explanations)

    if not st.session_state.quiz_submitted:
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("📤 Submit Quiz", type="primary", use_container_width=True):
                st.session_state.quiz_submitted = True
                st.session_state.end_time = datetime.now()
                st.rerun()


def render_results_tab():
    st.header("📊 Quiz Results")

    if not st.session_state.quiz_submitted:
        st.info("Complete and submit the quiz to view your results")
        return

    quiz_data = st.session_state.quiz_data
    results = calculate_results(quiz_data, st.session_state.user_answers)
    minutes, seconds = calculate_time_taken(
        st.session_state.get("start_time"),
        st.session_state.get("end_time"),
    )

    st.markdown("### 🎯 Overall Performance")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Score", f"{results['correct_count']}/{results['total_questions']}")
    with col2:
        st.metric("Percentage", f"{results['score_percentage']:.1f}%")
    with col3:
        st.metric("Points", f"{results['earned_points']}/{results['total_points']}")
    with col4:
        st.metric("Time Taken", f"{minutes}m {seconds}s")

    st.markdown("### 📈 Grade")
    feedback_type, feedback_message = get_grade_feedback(results["score_percentage"])
    getattr(st, feedback_type)(feedback_message)

    st.markdown("### 📊 Performance by Domain")
    for domain, stats in results["domain_stats"].items():
        domain_percentage = (stats["correct"] / stats["total"] * 100) if stats["total"] > 0 else 0
        col1, col2 = st.columns([3, 1])
        with col1:
            st.progress(
                domain_percentage / 100,
                text=(
                    f"{domain}: {stats['correct']}/{stats['total']} "
                    f"({domain_percentage:.0f}%)"
                ),
            )
        with col2:
            st.markdown(get_domain_label(domain_percentage))

    st.markdown("---")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄 Generate New Quiz", use_container_width=True):
            reset_quiz_state()
            st.rerun()
    with col2:
        if st.button("📄 Export Results", use_container_width=True):
            st.info("Export feature coming soon!")


def main():
    st.set_page_config(**PAGE_CONFIG)
    init_session_state()
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
    st.markdown(APP_TITLE_HTML, unsafe_allow_html=True)
    st.markdown(APP_SUBTITLE_HTML, unsafe_allow_html=True)

    sidebar_settings = render_sidebar()
    tab1, tab2, tab3 = st.tabs(TAB_TITLES)

    with tab1:
        render_upload_tab(sidebar_settings[0])
    with tab2:
        render_generate_tab(*sidebar_settings)
    with tab3:
        render_results_tab()

    st.markdown("---")
    st.markdown(FOOTER_HTML, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
