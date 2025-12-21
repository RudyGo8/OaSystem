from django.shortcuts import render

# Create your views here.
from rest_framework.generics import ListAPIView
from apps.ai_auth.models import AIDepartment
from apps.ai_auth.serializers import DepartmentSerializer


class DepartmentListView(ListAPIView):
    queryset = AIDepartment.objects.all()
    serializer_class = DepartmentSerializer