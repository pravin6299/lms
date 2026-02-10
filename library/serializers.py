from rest_framework import serializers

from .models import Author, Book, BookReview, BorrowRequest, Genre, User

__all__ = [
    'UserRegisterSerializer',
    'AuthorSerializer',
    'GenreSerializer',
    'BookListSerializer',
    'BookDetailSerializer',
    'BookCreateUpdateSerializer',
    'BorrowRequestSerializer',
    'BorrowApproveRejectReturnSerializer',
    'BookReviewSerializer',
]


class UserRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password', 'role')
        extra_kwargs = {'role': {'default': User.Role.STUDENT}}

    def create(self, validated_data):
        role = validated_data.pop('role', User.Role.STUDENT)
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email', ''),
            password=validated_data['password'],
        )
        user.role = role
        user.save(update_fields=['role'])
        return user


class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = ('id', 'name', 'bio')


class GenreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = ('id', 'name')


class BookListSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source='author.name', read_only=True)
    genre_names = serializers.SerializerMethodField()

    class Meta:
        model = Book
        fields = (
            'id', 'title', 'author', 'author_name', 'genres', 'genre_names',
            'isbn', 'available_copies', 'total_copies',
        )

    def get_genre_names(self, obj) -> list[str]:
        return list(obj.genres.values_list('name', flat=True))


class BookDetailSerializer(BookListSerializer):
    author = AuthorSerializer(read_only=True)
    genres = GenreSerializer(many=True, read_only=True)

    class Meta(BookListSerializer.Meta):
        fields = (
            'id', 'title', 'author', 'genres', 'isbn',
            'available_copies', 'total_copies',
        )


class BookCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = ('id', 'title', 'author', 'genres', 'isbn', 'total_copies')
        extra_kwargs = {'total_copies': {'default': 1}}

    def validate_total_copies(self, value):
        if value < 0:
            raise serializers.ValidationError('total_copies must be >= 0')
        return value

    def create(self, validated_data):
        genres = validated_data.pop('genres', [])
        validated_data.setdefault('available_copies', validated_data.get('total_copies', 1))
        book = Book.objects.create(**validated_data)
        if genres:
            book.genres.set(genres)
        return book

    def update(self, instance, validated_data):
        genres = validated_data.pop('genres', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if genres is not None:
            instance.genres.set(genres)
        instance.save()
        return instance


class BorrowRequestSerializer(serializers.ModelSerializer):
    book_title = serializers.CharField(source='book.title', read_only=True)

    class Meta:
        model = BorrowRequest
        fields = (
            'id', 'book', 'book_title', 'user', 'status',
            'requested_at', 'approved_at', 'returned_at',
        )
        read_only_fields = ('user', 'status', 'requested_at', 'approved_at', 'returned_at')


class BorrowApproveRejectReturnSerializer(serializers.ModelSerializer):
    class Meta:
        model = BorrowRequest
        fields = ('id', 'status', 'approved_at', 'returned_at')


class BookReviewSerializer(serializers.ModelSerializer):
    user_username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = BookReview
        fields = ('id', 'user', 'user_username', 'book', 'rating', 'comment', 'created_at')
        read_only_fields = ('user', 'created_at')

    def validate_rating(self, value):
        if not (1 <= value <= 5):
            raise serializers.ValidationError('rating must be between 1 and 5')
        return value
