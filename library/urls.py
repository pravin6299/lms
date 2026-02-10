from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    RegisterView,
    TokenLoginView,
    BookListCreateView,
    BookDetailView,
    BookReviewListCreateView,
    AuthorListCreateView,
    GenreListCreateView,
    BorrowRequestListCreateView,
    BorrowApproveView,
    BorrowRejectView,
    BorrowReturnView,
)

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('token/', TokenLoginView.as_view(), name='token'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('books/', BookListCreateView.as_view(), name='book-list'),
    path('books/<int:pk>/', BookDetailView.as_view(), name='book-detail'),
    path('books/<int:pk>/reviews/', BookReviewListCreateView.as_view(), name='book-reviews'),
    path('authors/', AuthorListCreateView.as_view(), name='author-list'),
    path('genres/', GenreListCreateView.as_view(), name='genre-list'),
    path('borrow/', BorrowRequestListCreateView.as_view(), name='borrow-list'),
    path('borrow/<int:pk>/approve/', BorrowApproveView.as_view(), name='borrow-approve'),
    path('borrow/<int:pk>/reject/', BorrowRejectView.as_view(), name='borrow-reject'),
    path('borrow/<int:pk>/return/', BorrowReturnView.as_view(), name='borrow-return'),
]
