def get_question_options(question: dict):
    if question.get("type") == "true_false":
        return ["True", "False"]

    return [f"{key}: {value}" for key, value in question["options"].items()]


def normalize_selected_answer(question: dict, answer: str) -> str:
    if question.get("type") == "true_false":
        return answer

    return answer[0]


def calculate_results(quiz_data: dict, user_answers: dict) -> dict:
    correct_count = 0
    total_points = 0
    earned_points = 0
    domain_stats = {}

    for index, question in enumerate(quiz_data["questions"]):
        points = question.get("points", 1)
        total_points += points
        domain = question.get("domain", "General")

        if domain not in domain_stats:
            domain_stats[domain] = {"correct": 0, "total": 0}

        domain_stats[domain]["total"] += 1

        if user_answers.get(index) == question["correct_answer"]:
            correct_count += 1
            earned_points += points
            domain_stats[domain]["correct"] += 1

    total_questions = len(quiz_data["questions"])
    score_percentage = (correct_count / total_questions * 100) if total_questions > 0 else 0

    return {
        "correct_count": correct_count,
        "total_points": total_points,
        "earned_points": earned_points,
        "domain_stats": domain_stats,
        "total_questions": total_questions,
        "score_percentage": score_percentage,
    }


def calculate_time_taken(start_time, end_time):
    if not start_time or not end_time:
        return 0, 0

    time_taken = end_time - start_time
    minutes = int(time_taken.total_seconds() / 60)
    seconds = int(time_taken.total_seconds() % 60)
    return minutes, seconds


def get_grade_feedback(score_percentage: float):
    if score_percentage >= 90:
        return "success", "🌟 **Excellent!** Outstanding performance!"
    if score_percentage >= 80:
        return "success", "🎉 **Very Good!** Strong understanding!"
    if score_percentage >= 70:
        return "info", "👍 **Good!** Solid knowledge!"
    if score_percentage >= 60:
        return "warning", "📚 **Pass** - Review weak areas"
    return "error", "📖 **Need Improvement** - More study required"


def get_domain_label(domain_percentage: float) -> str:
    if domain_percentage >= 80:
        return "✅ Strong"
    if domain_percentage >= 60:
        return "⚠️ Review"
    return "❌ Weak"
