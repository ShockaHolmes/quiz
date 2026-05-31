import random
from django.db import models
from django.contrib.auth.models import User

DEFAULT_QUESTIONS_PER_SESSION = 7  # 5–10 range; change as desired


class Question(models.Model):
    text = models.CharField(max_length=255)
    options = models.JSONField()
    correct_index = models.IntegerField()
    level = models.IntegerField()

    def __str__(self):
        return f"Level {self.level}: {self.text[:50]}"


class QuizSession(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    level = models.IntegerField()
    current_question = models.ForeignKey(
        Question, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='current_in_sessions'
    )
    session_questions = models.ManyToManyField(
        Question, blank=True, related_name='sessions'
    )
    score = models.IntegerField(default=0)
    completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - Level {self.level}"

    @classmethod
    def start_new(cls, user, level, num_questions=DEFAULT_QUESTIONS_PER_SESSION):
        """Create a new session with num_questions randomly chosen questions for the level."""
        pool = list(Question.objects.filter(level=level))
        if not pool:
            raise ValueError(f"No questions available for level {level}.")
        num_questions = max(5, min(10, num_questions))
        chosen = random.sample(pool, min(num_questions, len(pool)))
        session = cls.objects.create(user=user, level=level)
        session.session_questions.set(chosen)
        session.current_question = chosen[0]
        session.save()
        return session

    def get_next_question(self):
        """Return the next unanswered question in this session, or None if done."""
        answered_ids = self._answered_ids()
        remaining = self.session_questions.exclude(id__in=answered_ids).order_by('?')
        return remaining.first()

    def _answered_ids(self):
        return list(
            self.answers.values_list('question_id', flat=True)
        )

class Answer(models.Model):
    session = models.ForeignKey(QuizSession, on_delete=models.CASCADE, related_name='answers')
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    selected_index = models.IntegerField()
    is_correct = models.BooleanField()

    def __str__(self):
        return f"Session {self.session_id} – Q{self.question_id}: {'✓' if self.is_correct else '✗'}"


class UserProgress(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    highest_level = models.IntegerField(default=1)

    def __str__(self):
        return f"{self.user.username} Progress"
