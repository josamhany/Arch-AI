"""Versioned onboarding API routes."""

from django.urls import path

from .views import QuestionsView, ResultView, SubmitView

app_name = "onboarding"

urlpatterns = [
    path("onboarding/questions", QuestionsView.as_view(), name="questions"),
    path("onboarding/submit", SubmitView.as_view(), name="submit"),
    path("onboarding/result", ResultView.as_view(), name="result"),
]
