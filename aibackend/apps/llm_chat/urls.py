from django.urls import path
from .views import ChatSessionListView, ChatMessageView, KnowledgeBaseView

urlpatterns = [
    path('sessions', ChatSessionListView.as_view()),
    path('sessions/<int:session_id>/message', ChatMessageView.as_view()),
    path('knowledge', KnowledgeBaseView.as_view()),
    path('knowledge/<int:kb_id>', KnowledgeBaseView.as_view()),
]
