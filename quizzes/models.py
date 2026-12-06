import uuid

from django.conf import settings
from django.db import models


class Quiz(models.Model):
    class Category(models.TextChoices):
        COMPUTING = "computing", "Computing"
        MATH = "math", "Mathematics"
        SCIENCE = "science", "Science"
        GENERAL = "general", "General knowledge"

    title = models.CharField(max_length=120)
    description = models.CharField(max_length=240)
    category = models.CharField(
        max_length=12,
        choices=Category.choices,
        default=Category.GENERAL,
    )
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["pk"]
        verbose_name_plural = "quizzes"

    def __str__(self):
        return self.title


class Question(models.Model):
    LETTERS = ("A", "B", "C", "D")

    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="questions")
    prompt = models.CharField(max_length=280)
    option_a = models.CharField("option A", max_length=200)
    option_b = models.CharField("option B", max_length=200)
    option_c = models.CharField("option C", max_length=200)
    option_d = models.CharField("option D", max_length=200)
    correct_option = models.CharField(
        max_length=1,
        choices=[(letter, f"Option {letter}") for letter in LETTERS],
    )

    class Meta:
        ordering = ["pk"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(correct_option__in=("A", "B", "C", "D")),
                name="question_correct_option_is_valid",
            ),
        ]

    def __str__(self):
        return self.prompt

    @property
    def options(self):
        return (
            ("A", self.option_a),
            ("B", self.option_b),
            ("C", self.option_c),
            ("D", self.option_d),
        )


class Result(models.Model):
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="quiz_results",
    )
    quiz = models.ForeignKey(Quiz, null=True, on_delete=models.SET_NULL)
    quiz_title = models.CharField(max_length=120)
    submission_id = models.UUIDField(default=uuid.uuid4, editable=False)
    score = models.PositiveIntegerField()
    total = models.PositiveIntegerField()
    answers = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-pk"]
        constraints = [
            models.UniqueConstraint(
                fields=["student", "quiz", "submission_id"],
                name="unique_quiz_submission",
            ),
        ]

    def __str__(self):
        return f"{self.quiz_title} ({self.score}/{self.total})"
