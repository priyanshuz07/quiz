from django.contrib.auth import views as auth_views
from django.urls import path

from . import views


app_name = "quizzes"

urlpatterns = [
    path("", views.quiz_list, name="quiz_list"),
    path("register/", views.register, name="register"),
    path("login/", auth_views.LoginView.as_view(), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("quizzes/<int:quiz_id>/", views.attempt_quiz, name="attempt_quiz"),
    path("results/", views.result_history, name="result_history"),
    path("results/<int:result_id>/", views.result_detail, name="result_detail"),
]
