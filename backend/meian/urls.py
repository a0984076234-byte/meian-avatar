from django.urls import path

from .views import (
    CharacterListView, ChatView, HealthView, ModelInfoView, ProjectListView,
    SourceListView, SpeechView, TagListView,
)

urlpatterns = [
    path("health/", HealthView.as_view()),
    path("characters/", CharacterListView.as_view()),
    path("model/", ModelInfoView.as_view()),
    path("chat/", ChatView.as_view()),
    path("speech/", SpeechView.as_view()),
    path("sources/", SourceListView.as_view()),
    path("sources/<int:pk>/", SourceListView.as_view()),
    path("tags/", TagListView.as_view()),
    path("projects/", ProjectListView.as_view()),
]
