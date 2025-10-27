from django import forms
from .models import Quiz, Question

class QuizForm(forms.ModelForm):
    class Meta:
        model = Quiz
        fields = ['title', 'description']  # You can add more fields if needed.


class QuestionForm(forms.Form):
    question = forms.CharField(max_length=500, label="Question")
    time_limit = forms.IntegerField(label="Time Limit (seconds)")
    points = forms.IntegerField(label="Points")
    options = forms.CharField(widget=forms.Textarea, label="Options (comma separated)")
    correct_option = forms.IntegerField(label="Correct Option (index of the correct option)")


from django import forms

class RoomCodeForm(forms.Form):
    code = forms.CharField(
        max_length=8,
        label="Room code",
        widget=forms.TextInput(attrs={"placeholder": "e.g. A1B2C3"})
    )

class NicknameForm(forms.Form):
    nickname = forms.CharField(
        max_length=20,
        label="Nickname",
        widget=forms.TextInput(attrs={"placeholder": "Pick a nickname"})
    )
