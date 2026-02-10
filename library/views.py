from django.contrib.auth import authenticate
from django.db import IntegrityError
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.pagination import PageNumberPagination
from rest_framework.filters import SearchFilter, OrderingFilter

from .filters import BookFilter
from .jwt_auth import get_tokens_for_user
from .models import Author, Book, BookReview, BorrowRequest, Genre, User
from .permissions import IsLibrarian
from .serializers import (
    AuthorSerializer,
    BookCreateUpdateSerializer,
    BookDetailSerializer,
    BookListSerializer,
    BookReviewSerializer,
    BorrowRequestSerializer,
    UserRegisterSerializer,
    GenreSerializer,
)

__all__ = [
    'RegisterView',
    'TokenLoginView',
    'BookListCreateView',
    'BookDetailView',
    'BookReviewListCreateView',
    'AuthorListCreateView',
    'GenreListCreateView',
    'BorrowRequestListCreateView',
    'BorrowApproveView',
    'BorrowRejectView',
    'BorrowReturnView',
]


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        data = request.data if request.data else request.query_params.dict()
        if isinstance(data.get('role'), str):
            data = {**data, 'role': data['role'].upper()}
        ser = UserRegisterSerializer(data=data)
        ser.is_valid(raise_exception=True)
        user = ser.save()
        return Response(
            {'id': user.id, 'username': user.username, 'role': user.role},
            status=status.HTTP_201_CREATED,
        )


class TokenLoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        data = request.data if request.data else request.query_params.dict()
        username = data.get('username')
        password = data.get('password')
        print(username, password)
        if not username or not password:
            return Response(
                {'detail': 'username and password required'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user = authenticate(request, username=username, password=password)
        print(user)
        if not user:
            return Response(
                {'detail': 'Invalid credentials'},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        return Response(get_tokens_for_user(user))




def _book_queryset():
    return Book.objects.all().select_related('author').prefetch_related('genres')


class BookListCreateView(APIView):
    permission_classes = [IsAuthenticated]
    search_fields = ['title', 'isbn', 'author__name']
    ordering_fields = ['title', 'available_copies', '-title', '-available_copies']

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAuthenticated(), IsLibrarian()]
        return [IsAuthenticated()]

    def get(self, request):
        qs = _book_queryset()
        qs = BookFilter(request.GET, queryset=qs).qs
        qs = SearchFilter().filter_queryset(request, qs, self)
        qs = OrderingFilter().filter_queryset(request, qs, self)
        paginator = PageNumberPagination()
        page = paginator.paginate_queryset(qs, request)
        ser = BookListSerializer(page, many=True)
        return paginator.get_paginated_response(ser.data)

 
    def post(self, request):
        data = request.query_params.copy()
        data.update(request.data)

        serializer = BookCreateUpdateSerializer(data=data)
        serializer.is_valid(raise_exception=True)

        total = serializer.validated_data.get('total_copies', 1)
        serializer.save(available_copies=total)

        return Response(serializer.data, status=status.HTTP_201_CREATED)


class BookDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.request.method in ('PUT', 'PATCH', 'DELETE'):
            return [IsAuthenticated(), IsLibrarian()]
        return [IsAuthenticated()]

    def get(self, request, pk):
        book = get_object_or_404(_book_queryset(), pk=pk)
        ser = BookDetailSerializer(book)
        return Response(ser.data)

    def put(self, request, pk):
        book = get_object_or_404(Book, pk=pk)
        ser = BookCreateUpdateSerializer(book, data=request.data, partial=False)
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response(ser.data)

    def patch(self, request, pk):
        book = get_object_or_404(Book, pk=pk)
        ser = BookCreateUpdateSerializer(book, data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response(ser.data)

    def delete(self, request, pk):
        book = get_object_or_404(Book, pk=pk)
        book.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class BookReviewListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        book = get_object_or_404(Book, pk=pk)
        qs = book.reviews.all().select_related('user')
        ser = BookReviewSerializer(qs, many=True)
        return Response(ser.data)

    def post(self, request, pk):
        book = get_object_or_404(Book, pk=pk)
        if book.reviews.filter(user=request.user).exists():
            return Response(
                {'detail': 'You have already reviewed this book.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        # Accept rating/comment from query params or body (body overrides)
        query = request.query_params.dict()
        body = request.data.dict() if hasattr(request.data, 'dict') else (request.data or {})
        data = {**query, **body, 'book': book.pk}
        # Coerce rating to int when coming from query string
        if 'rating' in data and data['rating'] is not None:
            data['rating'] = int(data['rating'])
        ser = BookReviewSerializer(data=data, context={'request': request})
        ser.is_valid(raise_exception=True)
        try:
            ser.save(user=request.user)
        except IntegrityError:
            return Response(
                {'detail': 'You have already reviewed this book.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(ser.data, status=status.HTTP_201_CREATED)


class AuthorListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAuthenticated(), IsLibrarian()]
        return [IsAuthenticated()]

    def get(self, request):
        qs = Author.objects.all().order_by('name')
        ser = AuthorSerializer(qs, many=True)
        return Response(ser.data)

    def post(self, request):
        data = {**request.query_params.dict(), **(request.data or {})}
        ser = AuthorSerializer(data=data)
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response(ser.data, status=status.HTTP_201_CREATED)


class GenreListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAuthenticated(), IsLibrarian()]
        return [IsAuthenticated()]

    def get(self, request):
        qs = Genre.objects.all().order_by('name')
        ser = GenreSerializer(qs, many=True)
        return Response(ser.data)

    def post(self, request):
        data = {**request.query_params.dict(), **(request.data or {})}
        ser = GenreSerializer(data=data)
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response(ser.data, status=status.HTTP_201_CREATED)


class BorrowRequestListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = BorrowRequest.objects.filter(user=request.user).select_related('book', 'user')
        ser = BorrowRequestSerializer(qs, many=True)
        return Response(ser.data)

    def post(self, request):
        if request.user.role != User.Role.STUDENT:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied('Only students can request to borrow books.')
        data = {**request.query_params.dict(), **(request.data or {})}
        if data.get('book') != '':
            try:
                data['book'] = int(data['book'])
            except (ValueError, TypeError, KeyError):
                pass
        ser = BorrowRequestSerializer(data=data)
        ser.is_valid(raise_exception=True)
        book = ser.validated_data['book']
        if book.available_copies < 1:
            return Response({'detail': 'No copies available.'}, status=status.HTTP_400_BAD_REQUEST)
        ser.save(user=request.user)
        return Response(ser.data, status=status.HTTP_201_CREATED)


class BorrowApproveView(APIView):
    permission_classes = [IsAuthenticated, IsLibrarian]

    def patch(self, request, pk):
        req = get_object_or_404(BorrowRequest, pk=pk)
        if req.status != BorrowRequest.Status.PENDING:
            return Response({'detail': 'Request is not pending.'}, status=status.HTTP_400_BAD_REQUEST)
        if req.book.available_copies < 1:
            return Response({'detail': 'No copies available.'}, status=status.HTTP_400_BAD_REQUEST)
        req.status = BorrowRequest.Status.APPROVED
        req.approved_at = timezone.now()
        req.save(update_fields=['status', 'approved_at'])
        return Response(BorrowRequestSerializer(req).data)


class BorrowRejectView(APIView):
    permission_classes = [IsAuthenticated, IsLibrarian]

    def patch(self, request, pk):
        req = get_object_or_404(BorrowRequest, pk=pk)
        if req.status != BorrowRequest.Status.PENDING:
            return Response({'detail': 'Request is not pending.'}, status=status.HTTP_400_BAD_REQUEST)
        req.status = BorrowRequest.Status.REJECTED
        req.save(update_fields=['status'])
        return Response(BorrowRequestSerializer(req).data)


class BorrowReturnView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):
        req = get_object_or_404(BorrowRequest, pk=pk)
        if req.user != request.user and request.user.role != User.Role.LIBRARIAN:
            return Response({'detail': 'Not allowed.'}, status=status.HTTP_403_FORBIDDEN)
        if req.status != BorrowRequest.Status.APPROVED:
            return Response({'detail': 'Only approved requests can be returned.'}, status=status.HTTP_400_BAD_REQUEST)
        req.status = BorrowRequest.Status.RETURNED
        req.returned_at = timezone.now()
        req.save(update_fields=['status', 'returned_at'])
        return Response(BorrowRequestSerializer(req).data)
