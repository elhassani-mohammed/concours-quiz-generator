import json

from groq import Groq

from config import GROQ_MODEL


def extract_json_payload(response_text: str):
    """Extract a JSON object from a Groq response, with or without fences."""
    cleaned_text = response_text.strip()

    if "```json" in cleaned_text:
        json_start = cleaned_text.find("```json") + 7
        json_end = cleaned_text.find("```", json_start)
        cleaned_text = cleaned_text[json_start:json_end].strip()
    elif "```" in cleaned_text:
        json_start = cleaned_text.find("```") + 3
        json_end = cleaned_text.find("```", json_start)
        cleaned_text = cleaned_text[json_start:json_end].strip()

    return json.loads(cleaned_text)


def extract_topics_and_domains(text: str, api_key: str):
    """Extract exam metadata, domains, and topics from syllabus text."""
    client = Groq(api_key=api_key)

    prompt = f"""Analyze this exam syllabus/curriculum document and extract all academic topics, domains, and subjects mentioned.

Text:
{text[:10000]}

IMPORTANT: Identify the FIELDS OF STUDY mentioned (e.g., Mathematics, Physics, Law, Economics, etc.), not just topics from the document.

Return a JSON object with:
1. "domains": List of main academic fields (e.g., Mathematics, Physics, Chemistry, Law, etc.)
2. "topics": Detailed list of specific topics within each domain
3. "exam_type": Type of exam (e.g., "Engineering Entrance", "Medical School", "Civil Service", etc.)
4. "level": Academic level (e.g., "Undergraduate", "Graduate", "Professional", etc.)

Format:
{{
    "exam_type": "exam type here",
    "level": "academic level",
    "domains": [
        {{
            "name": "Domain Name",
            "topics": ["topic1", "topic2", "topic3"]
        }}
    ]
}}
"""

    response = client.chat.completions.create(
        messages=[{"role": "user", "content": prompt}],
        model=GROQ_MODEL,
        temperature=0.3,
        max_tokens=2000,
    )

    return extract_json_payload(response.choices[0].message.content)


def generate_professional_quiz(
    api_key: str,
    domains_topics,
    num_questions: int,
    difficulty: str,
    language: str,
    question_type: str,
    include_explanations: bool,
):
    """Generate professional quiz questions based on selected domains and topics."""
    client = Groq(api_key=api_key)

    topics_text = "\n".join(
        f"- {domain['name']}: {', '.join(domain['topics'])}"
        for domain in domains_topics
    )

    prompt = f"""You are a professional exam question writer. Generate {num_questions} high-quality {question_type} questions for a {difficulty} level examination in {language}.

CRITICAL INSTRUCTIONS:
- Generate questions about the ACADEMIC FIELDS themselves, NOT about the syllabus document
- Questions should test ACTUAL KNOWLEDGE in these domains
- Use professional exam standards
- Questions should be clear, unambiguous, and academically rigorous
- Avoid trick questions or overly complex wording

Academic Domains and Topics to cover:
{topics_text}

Difficulty Level: {difficulty}
- Beginner: Basic concepts and definitions
- Intermediate: Application and understanding
- Advanced: Analysis and synthesis
- Expert: Complex problem-solving and critical thinking

Question Type: {question_type}

Requirements:
1. Distribute questions across all selected domains
2. Each question should have 4 options (A, B, C, D) for Multiple Choice
3. Only ONE correct answer per question
4. Include field/topic tag for each question
5. {"Include detailed explanations for correct answers" if include_explanations else "Brief explanations only"}
6. Questions should test REAL knowledge, not document recall

Return JSON format:
{{
    "exam_info": {{
        "title": "Exam title",
        "total_questions": {num_questions},
        "difficulty": "{difficulty}",
        "estimated_time_minutes": calculated_time
    }},
    "questions": [
        {{
            "id": 1,
            "domain": "Domain name",
            "topic": "Specific topic",
            "question": "Question text?",
            "type": "multiple_choice" or "true_false",
            "options": {{
                "A": "Option A",
                "B": "Option B",
                "C": "Option C",
                "D": "Option D"
            }},
            "correct_answer": "A",
            "explanation": "Detailed explanation",
            "difficulty": "intermediate",
            "points": 1
        }}
    ]
}}
"""

    response = client.chat.completions.create(
        messages=[{"role": "user", "content": prompt}],
        model=GROQ_MODEL,
        temperature=0.7,
        max_tokens=8000,
    )

    return extract_json_payload(response.choices[0].message.content)
