from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.sessions.models import Session
from django.test import Client, TestCase
from django.urls import reverse

from .models import Question, Quiz, Result


User = get_user_model()
PASSWORD = "Orchid-Saturn!84"


class AuthenticationTests(TestCase):
    def test_registration_creates_a_student_with_a_database_session(self):
        client = Client(enforce_csrf_checks=True)
        register = reverse("quizzes:register")
        response = client.get(register)
        csrf_cookie = response.cookies["quizmaster_csrf"]
        self.assertEqual(csrf_cookie["domain"], "")

        response = client.post(
            register,
            {
                "username": "new_student",
                "password1": PASSWORD,
                "password2": PASSWORD,
                "csrfmiddlewaretoken": csrf_cookie.value,
                "is_staff": "on",
                "is_superuser": "on",
            },
        )
        self.assertRedirects(response, reverse("quizzes:quiz_list"))
        student = User.objects.get(username="new_student")
        self.assertTrue(student.check_password(PASSWORD))
        self.assertFalse(student.is_staff)
        self.assertFalse(student.is_superuser)

        session_cookie = response.cookies["quizmaster_session"]
        self.assertEqual(session_cookie["domain"], "")
        session = Session.objects.get(session_key=session_cookie.value)
        self.assertEqual(session.get_decoded()["_auth_user_id"], str(student.pk))
        self.assertIsNone(settings.SESSION_COOKIE_DOMAIN)
        self.assertIsNone(settings.CSRF_COOKIE_DOMAIN)

    def test_registration_returns_the_student_to_the_requested_quiz(self):
        quiz = Quiz.objects.get(title="Python Basics")
        attempt = reverse("quizzes:attempt_quiz", args=[quiz.pk])
        response = self.client.post(
            reverse("quizzes:register"),
            {"username": "returning_to_quiz", "password1": PASSWORD, "password2": PASSWORD, "next": attempt},
        )
        self.assertRedirects(response, attempt)

    def test_registration_ignores_an_external_redirect(self):
        response = self.client.post(
            reverse("quizzes:register"),
            {
                "username": "student",
                "password1": PASSWORD,
                "password2": PASSWORD,
                "next": "https://example.org/",
            },
        )
        self.assertRedirects(response, reverse("quizzes:quiz_list"))

    def test_login_checks_password_and_logout_ends_the_session(self):
        student = User.objects.create_user("student", password=PASSWORD)
        login = reverse("quizzes:login")
        logout = reverse("quizzes:logout")
        history = reverse("quizzes:result_history")

        response = self.client.post(login, {"username": student.username, "password": "wrong"})
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)

        response = self.client.post(
            login, {"username": student.username, "password": PASSWORD, "next": history}
        )
        self.assertRedirects(response, history)
        self.assertEqual(self.client.get(logout).status_code, 405)
        self.assertRedirects(self.client.post(logout), reverse("quizzes:quiz_list"))
        self.assertRedirects(self.client.get(history), f"{login}?next={history}")


class QuizTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.quiz = Quiz.objects.get(title="Python Basics")
        cls.questions = list(cls.quiz.questions.all())
        cls.student = User.objects.create_user("student")
        cls.other_student = User.objects.create_user("classmate")

    def setUp(self):
        self.attempt_url = reverse("quizzes:attempt_quiz", args=[self.quiz.pk])
        self.history_url = reverse("quizzes:result_history")

    def answer_data(self, client):
        form = client.get(self.attempt_url).context["form"]
        return {
            "submission_id": str(form["submission_id"].value()),
            **{f"question_{question.pk}": question.correct_option for question in self.questions},
        }

    def test_migrations_supply_three_quizzes_with_five_four_option_questions_each(self):
        self.assertEqual(Quiz.objects.count(), 3)
        response = self.client.get(reverse("quizzes:quiz_list"))
        for quiz in Quiz.objects.all():
            self.assertContains(response, quiz.title)
            self.assertEqual(quiz.questions.count(), 5)
            for question in quiz.questions.all():
                self.assertEqual(len(dict(question.options)), 4)
                self.assertIn(question.correct_option, dict(question.options))

    def test_catalog_and_attempt_hide_empty_and_unpublished_quizzes(self):
        empty = Quiz.objects.create(title="Empty quiz", description="Waiting for questions.")
        draft = Quiz.objects.create(title="Draft quiz", description="In progress.", is_published=False)
        Question.objects.create(
            quiz=draft, prompt="Pick B.", option_a="A", option_b="B",
            option_c="C", option_d="D", correct_option="B",
        )
        self.client.force_login(self.student)
        response = self.client.get(reverse("quizzes:quiz_list"))
        for quiz in (empty, draft):
            with self.subTest(quiz=quiz.title):
                self.assertNotContains(response, quiz.title)
                url = reverse("quizzes:attempt_quiz", args=[quiz.pk])
                self.assertEqual(self.client.get(url).status_code, 404)

    def test_guests_must_log_in_to_attempt_or_see_results(self):
        login = reverse("quizzes:login")
        result_url = reverse("quizzes:result_detail", args=[1])
        for path in (self.attempt_url, self.history_url, result_url):
            with self.subTest(path=path):
                self.assertRedirects(self.client.get(path), f"{login}?next={path}")
        self.assertRedirects(
            self.client.post(self.attempt_url, {}),
            f"{login}?next={self.attempt_url}",
        )
        self.assertFalse(Result.objects.exists())

    def test_server_uses_saved_answers_to_score_and_displays_the_review(self):
        self.client.force_login(self.student)
        data = self.answer_data(self.client)
        data[f"question_{self.questions[0].pk}"] = "A"
        data[f"question_{self.questions[1].pk}"] = "D"
        data.update(score=99, total=99, student=self.other_student.pk)

        response = self.client.post(self.attempt_url, data)
        result = Result.objects.get()
        self.assertEqual((result.score, result.total), (3, 5))
        self.assertEqual(result.student, self.student)
        self.assertFalse(result.answers[0]["is_correct"])
        self.assertTrue(result.answers[2]["is_correct"])
        self.assertRedirects(response, reverse("quizzes:result_detail", args=[result.pk]))
        review = self.client.get(response.url)
        self.assertContains(review, "Correct answer <strong>def</strong>", html=True)
        self.assertContains(review, "Your answer <strong>func</strong>", html=True)

    def test_incomplete_or_invalid_submissions_are_rejected(self):
        self.client.force_login(self.student)
        data = self.answer_data(self.client)
        first_field = f"question_{self.questions[0].pk}"
        del data[first_field]
        response = self.client.post(self.attempt_url, data)
        self.assertContains(response, "Choose an answer for this question.")
        self.assertFalse(Result.objects.exists())

        data[first_field] = "Z"
        response = self.client.post(self.attempt_url, data)
        self.assertContains(response, "Choose one of the four available options.")
        self.assertFalse(Result.objects.exists())

    def test_submission_requires_a_csrf_token(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.student)
        data = self.answer_data(client)
        self.assertEqual(client.post(self.attempt_url, data).status_code, 403)
        self.assertFalse(Result.objects.exists())

    def test_a_retried_post_returns_the_same_result(self):
        self.client.force_login(self.student)
        data = self.answer_data(self.client)
        first_response = self.client.post(self.attempt_url, data)
        second_response = self.client.post(self.attempt_url, data)
        self.assertEqual(first_response.url, second_response.url)
        self.assertEqual(Result.objects.count(), 1)

        new_attempt = self.answer_data(self.client)
        self.client.post(self.attempt_url, new_attempt)
        self.assertEqual(Result.objects.count(), 2)

    def test_students_can_only_view_their_own_results(self):
        self.client.force_login(self.student)
        first_response = self.client.post(self.attempt_url, self.answer_data(self.client))

        self.client.force_login(self.other_student)
        other_response = self.client.post(self.attempt_url, self.answer_data(self.client))
        self.assertEqual(self.client.get(first_response.url).status_code, 404)
        self.assertContains(self.client.get(other_response.url), "Quiz complete!")

        history = self.client.get(self.history_url)
        self.assertContains(history, f'href="{other_response.url}"')
        self.assertNotContains(history, f'href="{first_response.url}"')
        self.assertIn("no-store", history.headers["Cache-Control"])

    def test_result_review_survives_question_edits_and_quiz_deletion(self):
        self.client.force_login(self.student)
        response = self.client.post(self.attempt_url, self.answer_data(self.client))

        Question.objects.filter(pk=self.questions[0].pk).update(
            prompt="Replacement question", option_c="Replacement answer"
        )
        self.assertContains(self.client.get(response.url), "Correct answer <strong>def</strong>", html=True)

        self.quiz.delete()
        review = self.client.get(response.url)
        self.assertContains(review, "Python Basics")
        self.assertContains(review, "Correct answer <strong>def</strong>", html=True)
        self.assertIsNone(Result.objects.get().quiz)


class AdminTests(TestCase):
    def test_admin_can_create_a_quiz_with_an_inline_question(self):
        staff = User.objects.create_superuser("manager", password=PASSWORD)
        self.client.force_login(staff)
        response = self.client.post(
            reverse("admin:quizzes_quiz_add"),
            {
                "title": "Admin practice",
                "description": "A quiz created through Django Admin.",
                "category": Quiz.Category.GENERAL,
                "is_published": "on",
                "questions-TOTAL_FORMS": 1,
                "questions-INITIAL_FORMS": 0,
                "questions-0-prompt": "Pick the fourth letter.",
                "questions-0-option_a": "A",
                "questions-0-option_b": "B",
                "questions-0-option_c": "C",
                "questions-0-option_d": "D",
                "questions-0-correct_option": "D",
                "_save": "Save",
            },
        )
        self.assertRedirects(response, reverse("admin:quizzes_quiz_changelist"))
        quiz = Quiz.objects.get(title="Admin practice")
        question = quiz.questions.get()
        self.assertEqual(question.correct_option, "D")
        self.assertEqual(dict(question.options), {"A": "A", "B": "B", "C": "C", "D": "D"})
        self.assertContains(self.client.get(reverse("quizzes:quiz_list")), quiz.title)

    def test_students_cannot_use_the_admin(self):
        self.client.force_login(User.objects.create_user("student"))
        admin_add = reverse("admin:quizzes_quiz_add")
        admin_login = reverse("admin:login")
        self.assertRedirects(self.client.get(admin_add), f"{admin_login}?next={admin_add}")
