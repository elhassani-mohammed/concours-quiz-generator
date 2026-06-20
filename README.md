# Concours Quiz Generator

`Concours Quiz Generator` is a Streamlit app that reads a syllabus PDF, extracts academic domains and topics with Groq, generates a professional quiz, and scores the user interactively.

## 📱 App Link

**Try it here:** [https://concours-quiz-generator.streamlit.app](https://concours-quiz-generator.streamlit.app)

## Features

- Upload a PDF syllabus, curriculum, or study guide
- Extract domains and topics from the uploaded document
- Select which domains and topics to include
- Generate a quiz in multiple languages and difficulty levels
- Answer questions directly in the app
- Review detailed results by score and domain

## Project Structure

```text
concours_quiz_generator/
|-- app.py
|-- config.py
|-- groq_service.py
|-- pdf_utils.py
|-- quiz_logic.py
|-- requirements.txt
|-- state.py
`-- README.md
```

- `app.py`: Streamlit page flow and tab rendering
- `config.py`: Shared app constants, text, and UI options
- `groq_service.py`: Groq API prompts and JSON response parsing
- `pdf_utils.py`: PDF text extraction
- `quiz_logic.py`: Answer normalization, scoring, and feedback helpers
- `state.py`: Session-state initialization and reset helpers

## Requirements

Install the dependencies from `requirements.txt`:

```bash
pip install -r requirements.txt
```

## Run The App

From the `concours_quiz_generator` directory:

```bash
streamlit run app.py
```

## How To Use

1. Enter your Groq API key in the sidebar.
2. Upload a PDF syllabus or curriculum.
3. Extract domains and topics from the document.
4. Select the domains and topics you want in the quiz.
5. Configure question count, difficulty, language, and question type.
6. Generate the quiz.
7. Answer the questions and submit.
8. Review your final results and domain-level performance.

## Notes

- The app expects Groq to return valid JSON for topic extraction and quiz generation.
- The current export button is still a placeholder and shows `Export feature coming soon!`.
- Quiz timing is tracked from generation time to submission time.

## Example Workflow

```text
Upload a civil service exam syllabus PDF, extract the domains,
select public law and administrative organization topics,
then generate an intermediate French quiz.
```
