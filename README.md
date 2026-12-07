# cybersecuritybase-project-1
This project demonstrates five vulnerabilities from the OWASP Top 10 (2021) list and their corresponding fixes

## Installation
From the repository root, enter the Django project directory:

```bash
cd mysite
python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install "Django==6.1.1" django-ratelimit

python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000/ in your browser.
