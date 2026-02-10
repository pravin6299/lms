# LMS — Library Management System

A Django REST API for managing a library: books, authors, genres, borrow requests, and reviews. Includes JWT authentication and role-based access (Student / Librarian).

## Tech Stack

- **Django**
- **Django REST Framework**
- **drf-yasg** — Swagger/OpenAPI docs

## Requirements

- Python 3.10+
- See `requirements.txt` for pinned versions

## Setup

1. **Create and activate a virtual environment** (optional but recommended):

   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # Linux/macOS
   source venv/bin/activate
   ```

2. **Install dependencies**:

   ```bash
   pip install -r requirements.txt
   ```

3. **Apply migrations**:

   ```bash
   python manage.py migrate
   ```

4. **Create a superuser** (optional, for Django admin):

   ```bash
   python manage.py createsuperuser
   ```

5. **Run the development server**:

   ```bash
   python manage.py runserver
   ```

- API base: **http://127.0.0.1:8000/api/**
- Swagger UI: **http://127.0.0.1:8000/swagger/**
- ReDoc: **http://127.0.0.1:8000/redoc/**
- Django Admin: **http://127.0.0.1:8000/admin/**

## API Overview

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/register/` | POST | Register a new user |
| `/api/token/` | POST | Obtain JWT access + refresh tokens (login) |
| `/api/token/refresh/` | POST | Refresh access token |
| `/api/books/` | GET, POST | List/create books |
| `/api/books/<id>/` | GET | Book detail |
| `/api/books/<id>/reviews/` | GET, POST | List/create reviews for a book |
| `/api/authors/` | GET, POST | List/create authors |
| `/api/genres/` | GET, POST | List/create genres |
| `/api/borrow/` | GET, POST | List/create borrow requests |
| `/api/borrow/<id>/approve/` | POST | Approve borrow (librarian) |
| `/api/borrow/<id>/reject/` | POST | Reject borrow (librarian) |
| `/api/borrow/<id>/return/` | POST | Mark book as returned |

## Roles

- **Student** — Browse books, request borrows, write reviews.
- **Librarian** — Same as student, plus approve/reject/return borrow requests and manage catalog (authors, genres, books as per your permissions).

## Project Structure

```
test2/
├── lms_project/       # Django project settings and root URLs
│   ├── settings.py
│   └── urls.py
├── library/           # Main app: models, views, serializers, JWT auth
│   ├── models.py      # User, Author, Genre, Book, BorrowRequest, BookReview
│   ├── views.py
│   ├── serializers.py
│   ├── urls.py
│   └── ...
├── manage.py
├── requirements.txt
└── README.md
```

## License

Use as needed for your project.
