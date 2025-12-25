from django.urls import path
from .views import MCPServerListView, MCPServerDetailView, MCPServerStatusView, MCPServerTestView

urlpatterns = [
    path('servers', MCPServerListView.as_view()),
    path('servers/<int:server_id>', MCPServerDetailView.as_view()),
    path('servers/<int:server_id>/status', MCPServerStatusView.as_view()),
    path('servers/<int:server_id>/test', MCPServerTestView.as_view()),
]
