from django.contrib import admin

from .models import Question, Quiz


class QuestionInline(admin.StackedInline):
    model = Question
    extra = 1
    fields = ("prompt", ("option_a", "option_b"), ("option_c", "option_d"), "correct_option")


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "is_published")
    list_filter = ("category", "is_published")
    search_fields = ("title",)
    inlines = [QuestionInline]
