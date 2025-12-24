'''
@create_time: 2025/12/24 下午1:39
@Author: GeChao
@File: pagination.py
'''
from rest_framework.pagination import PageNumberPagination


class StaffListPagination(PageNumberPagination):
    page_query_param = 'page'
    page_size = 4
    page_size_query_param = 'size'
