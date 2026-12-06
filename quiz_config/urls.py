from django.contrib import admin
from django.urls import include, path


admin.site.site_header = "QuizMaster administration"
admin.site.site_title = "QuizMaster admin"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("quizzes.urls")),
]
