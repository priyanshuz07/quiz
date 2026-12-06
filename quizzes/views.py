from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Count
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_safe

from .forms import QuizSubmissionForm
from .models import Quiz, Result


@require_safe
def quiz_list(request):
    quizzes = (
        Quiz.objects.filter(is_published=True)
        .annotate(question_count=Count("questions"))
        .filter(question_count__gt=0)
    )
    return render(request, "quizzes/quiz_list.html", {"quizzes": quizzes})


@never_cache
@require_http_methods(["GET", "HEAD", "POST"])
def register(request):
    next_url = request.POST.get("next") or request.GET.get("next", "")
    if not url_has_allowed_host_and_scheme(
        next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        next_url = ""

    if request.user.is_authenticated:
        return redirect(next_url or "quizzes:quiz_list")

    form = UserCreationForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        login(request, form.save())
        return redirect(next_url or "quizzes:quiz_list")

    return render(request, "registration/register.html", {"form": form, "next": next_url})


@never_cache
@login_required
@require_http_methods(["GET", "HEAD", "POST"])
def attempt_quiz(request, quiz_id):
    quiz = get_object_or_404(Quiz, pk=quiz_id, is_published=True)
    questions = list(quiz.questions.all())
    if not questions:
        raise Http404("This quiz has no questions yet.")

    form = QuizSubmissionForm(questions, data=request.POST if request.method == "POST" else None)
    if form.is_valid():
        answers = []
        for question in questions:
            selected = form.cleaned_data[f"question_{question.pk}"]
            options = dict(question.options)
            answers.append(
                {
                    "prompt": question.prompt,
                    "selected": options[selected],
                    "correct": options[question.correct_option],
                    "is_correct": selected == question.correct_option,
                }
            )

        # Save answer text with the result so later quiz edits preserve the review.
        result, _ = Result.objects.get_or_create(
            student=request.user,
            quiz=quiz,
            submission_id=form.cleaned_data["submission_id"],
            defaults={
                "quiz_title": quiz.title,
                "score": sum(answer["is_correct"] for answer in answers),
                "total": len(answers),
                "answers": answers,
            },
        )
        return redirect("quizzes:result_detail", result_id=result.pk)

    return render(
        request,
        "quizzes/attempt.html",
        {"quiz": quiz, "form": form, "question_count": len(questions)},
    )


@never_cache
@login_required
@require_safe
def result_history(request):
    results = request.user.quiz_results.all()
    return render(request, "quizzes/result_history.html", {"results": results})


@never_cache
@login_required
@require_safe
def result_detail(request, result_id):
    result = get_object_or_404(request.user.quiz_results, pk=result_id)
    return render(request, "quizzes/result_detail.html", {"result": result})
