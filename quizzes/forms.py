import uuid

from django import forms


class QuizSubmissionForm(forms.Form):
    submission_id = forms.UUIDField(widget=forms.HiddenInput, initial=uuid.uuid4)

    def __init__(self, questions, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for question in questions:
            self.fields[f"question_{question.pk}"] = forms.ChoiceField(
                label=question.prompt,
                choices=question.options,
                widget=forms.RadioSelect,
                error_messages={
                    "required": "Choose an answer for this question.",
                    "invalid_choice": "Choose one of the four available options.",
                },
            )
