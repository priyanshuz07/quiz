from django.db import migrations


SAMPLE_QUIZZES = [
    (
        "Python Basics",
        "computing",
        "Warm up with variables, lists, loops, and the building blocks of Python.",
        [
            ("Which keyword defines a function in Python?", ("func", "define", "def", "function"), "C"),
            ("What does len([4, 7, 9]) return?", ("2", "3", "4", "9"), "B"),
            ("Which option creates an empty dictionary?", ("[]", "()", "set()", "{}"), "D"),
            ("What is the value of 7 // 2?", ("3", "3.5", "4", "1"), "A"),
            (
                "Which values does range(3) produce?",
                ("1, 2, 3", "0, 1, 2", "0, 1, 2, 3", "3 only"),
                "B",
            ),
        ],
    ),
    (
        "Math Warm-Up",
        "math",
        "Give your number sense a quick stretch with algebra, percentages, and probability.",
        [
            ("What is 15% of 80?", ("8", "10", "12", "15"), "C"),
            ("Solve for x if 3x + 5 = 20.", ("5", "7", "8", "15"), "A"),
            ("What is the mean of 4, 6, 8, and 10?", ("6", "7", "8", "9"), "B"),
            (
                "What is the probability of rolling a 6 on a fair six-sided die?",
                ("1/2", "1/3", "1/5", "1/6"),
                "D",
            ),
            ("What is 2³ × 2²?", ("16", "24", "32", "64"), "C"),
        ],
    ),
    (
        "Science Explorer",
        "science",
        "Take a quick trip through cells, forces, and everyday chemistry.",
        [
            (
                "Which process uses light energy to make sugars in plants?",
                ("Photosynthesis", "Respiration", "Evaporation", "Fermentation"),
                "A",
            ),
            ("What is the SI unit of force?", ("Watt", "Joule", "Newton", "Pascal"), "C"),
            ("What is the chemical symbol for sodium?", ("S", "Na", "N", "So"), "B"),
            (
                "Which part of a typical human cell holds most of its DNA?",
                ("Cell membrane", "Ribosome", "Cytoplasm", "Nucleus"),
                "D",
            ),
            (
                "How is a solution with a pH of 7 classified at 25 °C?",
                ("Acidic", "Basic", "Neutral", "Salty"),
                "C",
            ),
        ],
    ),
]


def add_sample_quizzes(apps, schema_editor):
    Quiz = apps.get_model("quizzes", "Quiz")
    Question = apps.get_model("quizzes", "Question")
    database = schema_editor.connection.alias

    for title, category, description, questions in SAMPLE_QUIZZES:
        if Quiz.objects.using(database).filter(title=title).exists():
            continue

        quiz = Quiz.objects.using(database).create(
            title=title, category=category, description=description
        )
        for prompt, (option_a, option_b, option_c, option_d), correct_option in questions:
            Question.objects.using(database).create(
                quiz=quiz,
                prompt=prompt,
                option_a=option_a,
                option_b=option_b,
                option_c=option_c,
                option_d=option_d,
                correct_option=correct_option,
            )


class Migration(migrations.Migration):
    dependencies = [("quizzes", "0001_initial")]

    operations = [migrations.RunPython(add_sample_quizzes, migrations.RunPython.noop)]
