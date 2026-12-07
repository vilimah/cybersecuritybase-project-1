# cybersecuritybase-project-1
This project demonstrates five vulnerabilities from the OWASP Top 10 (2021) list and their corresponding fixes

## Installation
From the repository root, enter the Django project directory:

```bash
cd mysite
python3 -m venv .venv
source .venv/bin/activate

python3 -m pip install --upgrade pip
python3 -m pip install "Django==6.1.1" django-ratelimit

python3 manage.py migrate
python3 manage.py runserver
```

Open http://127.0.0.1:8000/ in your browser.
