from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.shortcuts import get_object_or_404, redirect, render

from .models import Answer, Question, QuizSession, UserProgress


# ─────────────────────────────────────────────
# Auth
# ─────────────────────────────────────────────

def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            UserProgress.objects.get_or_create(user=user)
            login(request, user)
            return redirect('quiz:home')
    else:
        form = UserCreationForm()
    return render(request, 'quiz/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('quiz:home')
    else:
        form = AuthenticationForm()
    return render(request, 'quiz/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('quiz:login')


# ─────────────────────────────────────────────
# Home / level select
# ─────────────────────────────────────────────

@login_required
def home_view(request):
    progress, _ = UserProgress.objects.get_or_create(user=request.user)
    levels = range(1, 6)
    return render(request, 'quiz/home.html', {
        'progress': progress,
        'levels': levels,
    })


# ─────────────────────────────────────────────
# Session – start
# ─────────────────────────────────────────────

@login_required
def start_session_view(request, level):
    progress, _ = UserProgress.objects.get_or_create(user=request.user)
    if level > progress.highest_level:
        return redirect('quiz:home')

    if request.method == 'POST':
        session = QuizSession.start_new(request.user, level)
        return redirect('quiz:question', session_id=session.pk)

    return render(request, 'quiz/start_session.html', {'level': level})


# ─────────────────────────────────────────────
# Session – question
# ─────────────────────────────────────────────

@login_required
def question_view(request, session_id):
    session = get_object_or_404(QuizSession, pk=session_id, user=request.user)

    if session.completed:
        return redirect('quiz:results', session_id=session.pk)

    question = session.get_next_question()
    if question is None:
        _complete_session(session)
        return redirect('quiz:results', session_id=session.pk)

    # Update current_question pointer
    session.current_question = question
    session.save(update_fields=['current_question'])

    total = session.session_questions.count()
    answered = session.answers.count()

    return render(request, 'quiz/question.html', {
        'session': session,
        'question': question,
        'answered': answered,
        'total': total,
        'progress_pct': int(answered / total * 100) if total else 0,
    })


# ─────────────────────────────────────────────
# Session – submit answer
# ─────────────────────────────────────────────

@login_required
def answer_view(request, session_id):
    if request.method != 'POST':
        return redirect('quiz:question', session_id=session_id)

    session = get_object_or_404(QuizSession, pk=session_id, user=request.user)
    if session.completed:
        return redirect('quiz:results', session_id=session.pk)

    question_id = request.POST.get('question_id')
    selected = request.POST.get('selected_index')

    if not question_id or selected is None:
        return redirect('quiz:question', session_id=session_id)

    question = get_object_or_404(
        Question, pk=question_id, sessions=session
    )

    # Guard: don't record the same question twice
    if session.answers.filter(question=question).exists():
        return redirect('quiz:question', session_id=session_id)

    try:
        selected_index = int(selected)
    except ValueError:
        return redirect('quiz:question', session_id=session_id)

    is_correct = selected_index == question.correct_index
    Answer.objects.create(
        session=session,
        question=question,
        selected_index=selected_index,
        is_correct=is_correct,
    )
    if is_correct:
        session.score += 1
        session.save(update_fields=['score'])

    return redirect('quiz:feedback', session_id=session.pk, question_id=question.pk)


# ─────────────────────────────────────────────
# Session – per-question feedback
# ─────────────────────────────────────────────

@login_required
def feedback_view(request, session_id, question_id):
    session = get_object_or_404(QuizSession, pk=session_id, user=request.user)
    question = get_object_or_404(Question, pk=question_id)
    answer = get_object_or_404(Answer, session=session, question=question)

    next_q = session.get_next_question()
    if next_q is None and not session.completed:
        _complete_session(session)

    return render(request, 'quiz/feedback.html', {
        'session': session,
        'question': question,
        'answer': answer,
        'next_url': (
            'quiz:results' if next_q is None
            else None
        ),
        'next_q': next_q,
    })


# ─────────────────────────────────────────────
# Session – results
# ─────────────────────────────────────────────

@login_required
def results_view(request, session_id):
    session = get_object_or_404(QuizSession, pk=session_id, user=request.user)
    answers = session.answers.select_related('question').all()
    total = session.session_questions.count()
    pct = int(session.score / total * 100) if total else 0

    return render(request, 'quiz/results.html', {
        'session': session,
        'answers': answers,
        'total': total,
        'pct': pct,
    })


# ─────────────────────────────────────────────
# Internal helpers
# ─────────────────────────────────────────────

def _complete_session(session):
    session.completed = True
    session.current_question = None
    session.save(update_fields=['completed', 'current_question'])

    progress, _ = UserProgress.objects.get_or_create(user=session.user)
    total = session.session_questions.count()
    # Unlock next level if player scores ≥ 60 %
    if total and session.score / total >= 0.6:
        next_level = session.level + 1
        if next_level <= 5 and progress.highest_level < next_level:
            progress.highest_level = next_level
            progress.save(update_fields=['highest_level'])
