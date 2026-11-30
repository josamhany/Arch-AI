"""Standard API pagination shared by M1 endpoints."""

from rest_framework.pagination import PageNumberPagination


class StandardPagination(PageNumberPagination):
    """Expose the API's stable count/next/previous/results envelope."""

    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100
