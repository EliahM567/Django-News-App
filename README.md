# Django News Application

**Author:** Eliah Meredith

---

# Project Description

This project is a Django-based role-based news platform.

It allows journalists to publish articles (independently or under a publisher), editors to approve journalist content, and readers to view articles or newsletters and subscribe to journalists or publishers to receive personalised news feeds.

The system includes features such as:

- User authentication
- Role-based permissions
- Article and newsletter management
- Subscription feeds
- Password reset via email
- REST API support using Django REST Framework

---

# Application Features

## User Roles

### Readers
- View approved articles
- Subscribe to publishers and journalists
- View personalised subscriber feeds

### Journalists
- Create articles
- Create newsletters
- Manage their own content (edit/delete)

### Editors
- Approve articles
- Edit/delete any article or newsletter

---

# Articles

- Create, update, and delete articles (role-based)
- Articles require editor approval before publishing
- Subscription-based article visibility filtering

---

# Newsletters

- Journalists can create newsletters
- Newsletters can include multiple articles
- Readers can view newsletter content

---

# Subscriptions

Readers can subscribe to:
- Publishers
- Journalists

Subscribers receive a personalised article feed based on their subscriptions.

---

# REST API (Django REST Framework)

## Authentication

This project uses token-based authentication.

## API Endpoints

```http
GET    /api/articles/                - All approved articles
GET    /api/articles/<id>/           - Single article
GET    /api/articles/subscribed/     - Subscribed feed

POST   /api/articles/                - Create article (journalists only)

PUT    /api/articles/<id>/           - Update article (journalist/editor)

DELETE /api/articles/<id>/           - Delete article (journalist/editor)

GET/POST /api/newsletters/           - Newsletter management
GET/POST /api/publishers/            - Publishers
GET/POST /api/journalists/           - Journalists
GET/POST /api/subscriptions/         - Subscriptions
```

---

# Authentication

To obtain an authentication token:

```http
POST /api/token/
```

Example request:

```json
{
  "username": "your_username",
  "password": "your_password"
}
```

---

# Testing

Run automated tests:

```bash
python manage.py test
```

### Tests Cover

- Authentication per role
- Article permissions
- Newsletter permissions
- Subscription filtering
- API endpoint responses
- Signal behaviour

---

# Signals

When an article is approved:

- Email notifications are sent to subscribers
- External posting functions are triggered (mocked during testing)

---

# Installation & Setup

## 1. Clone the Repository

```bash
git clone https://github.com/EliahM567/Django-News-App
cd django-news-app
```

---

## 2. Create a Virtual Environment

### Windows

```bash
python -m venv newsenv
newsenv\Scripts\activate
```

### Mac/Linux

```bash
python3 -m venv newsenv
source newsenv/bin/activate
```

---

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 4. Configure Environment Variables

Create a `.env` file inside the project directory.

Example:

```env
SECRET_KEY=your_secret_key
DEBUG=True

EMAIL_HOST_USER=your_email
EMAIL_HOST_PASSWORD=your_email_password

X_API_KEY=your_x_api_key
X_API_SECRET=your_x_api_secret
```

---

# SQLite3 Database Configuration

This project uses SQLite3 by default.

SQLite3 is lightweight, requires no additional installation, and is included with Python.

## Configure `settings.py`

Ensure your `DATABASES` configuration looks like this:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
```

---

## 6. Apply Database Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

---

## 7. Create a Superuser

```bash
python manage.py createsuperuser
```

---

## 8. Run the Development Server

```bash
python manage.py runserver
```

Open in your browser:

```text
http://127.0.0.1:8000
```

---

# Docker Setup

This project can also be run using Docker.

---

## 1. Install Docker

Download and install Docker Desktop:

- Windows/Mac: Install Docker Desktop
- Linux: Install Docker Engine

Verify installation:

```bash
docker --version
```

---

## 2. Create a Dockerfile

Create a file named `Dockerfile` in the root project directory.

```dockerfile
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
```

---

## 3. Create a `.dockerignore` File

Create a `.dockerignore` file in the root directory:

```text
newsenv/
__pycache__/
*.pyc
db.sqlite3
.env
.git
```

---

## 4. Build the Docker Image

Run the following command from the project root:

```bash
docker build -t django-news-app .
```

---

## 5. Run the Docker Container

```bash
docker run -p 8000:8000 django-news-app
```

---

## 6. Access the Application

Open in browser:

```text
http://127.0.0.1:8000
```

---

# Running Automated Tests

```bash
python manage.py test
```

---

# Tech Stack

- Python
- Django
- Django REST Framework
- SQLite3
- HTML / CSS
- Token Authentication
- Django Signals
- python-dotenv
- Docker

---
