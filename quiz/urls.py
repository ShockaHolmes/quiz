from django.urls import path
from . import views

app_name = 'quiz'

urlpatterns = [
    # Auth
    path('register/', views.register_view, name='register'),
    path('login/',    views.login_view,    name='login'),
    path('logout/',   views.logout_view,   name='logout'),

    # Home / level select
    path('',                              views.home_view,          name='home'),

    # Session flow
    path('level/<int:level>/start/',      views.start_session_view, name='start_session'),
    path('session/<int:session_id>/',     views.question_view,      name='question'),
    path('session/<int:session_id>/answer/', views.answer_view,     name='answer'),
    path('session/<int:session_id>/feedback/<int:question_id>/', views.feedback_view, name='feedback'),
    path('session/<int:session_id>/results/', views.results_view,   name='results'),
]
