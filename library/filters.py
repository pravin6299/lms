import django_filters
from django.db.models import Q

from .models import Book

__all__ = ['BookFilter']


class BookFilter(django_filters.FilterSet):
    author = django_filters.NumberFilter(field_name='author_id')
    genre = django_filters.NumberFilter(field_name='genres__id')
    title = django_filters.CharFilter(lookup_expr='icontains')
    search = django_filters.CharFilter(method='filter_search')
    ordering = django_filters.OrderingFilter(
        fields=(
            ('title', 'title'),
            ('-title', '-title'),
            ('available_copies', 'copies'),
            ('-available_copies', '-copies'),
        ),
    )

    class Meta:
        model = Book
        fields = ['author', 'genre', 'title']

    def filter_search(self, qs, name, value):
        if not value or not value.strip():
            return qs
        return qs.filter(
            Q(title__icontains=value) | Q(isbn__icontains=value) | Q(author__name__icontains=value)
        )
