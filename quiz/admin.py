from django.contrib import admin
from .models import Question, QuizSession, UserProgress, Answer

admin.site.register(Question)
admin.site.register(QuizSession)
admin.site.register(UserProgress)
admin.site.register(Answer)
