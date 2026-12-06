# QuizMaster

QuizMaster is a standalone Django app for practicing multiple-choice quizzes. Students can create an account, take a quiz, review their answers, and revisit their scores. The app includes Python Basics, Math Warm-Up, and Science Explorer, with five questions in each quiz.

## Setup

Use Python 3.10 or newer. Run the commands from the `QuizMaster` folder.

On macOS or Linux, create and activate the virtual environment.

```sh
python3 -m venv .venv
source .venv/bin/activate
```

On Windows PowerShell, use these commands to create and activate it.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install Django, generate the local key, and set up the database.

```sh
python -m pip install -r requirements.txt
python generate_secret.py
python manage.py migrate
```

The key generator creates `.secret_key` once and keeps it across restarts. Keep this file private. The migrations create `db.sqlite3` and load the three sample quizzes automatically.

Start the server.

```sh
python manage.py runserver 127.0.0.1:8002
```

Open [QuizMaster](http://127.0.0.1:8002/) in a browser on the machine running Django. Use **Create account** for a student account.

## Add quizzes in Django Admin

Create an admin account from the same virtual environment. Django prompts for your own credentials.

```sh
python manage.py createsuperuser
```

1. Sign in to [QuizMaster administration](http://127.0.0.1:8002/admin/).
2. Open **Quizzes**, choose **Add quiz**, and fill in the title, category, and description.
3. Under **Questions**, enter a prompt, four option texts, and the letter of the correct option. Use **Add another Question** to include more questions.
4. Select **Is published** and save. A quiz appears in the student library when it is published and has at least one question.

## Tests

```sh
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```

The tests cover account creation, login and logout, database sessions, quiz availability, form validation, CSRF, scoring, repeated submissions, answer review, result ownership, and admin access. Django runs the tests against a temporary test database.

## How the code works

| File or folder | Role |
| --- | --- |
| `quiz_config/` | Site configuration and root URLs. |
| `quizzes/models.py` | Quizzes, questions, and saved results. Each question has four option fields and one correct option. |
| `quizzes/forms.py` | Builds the quiz form and limits each answer to an available option. |
| `quizzes/views.py` | Lists quizzes, calculates scores, saves attempts, and checks result ownership. |
| `quizzes/migrations/` | Creates the database tables and loads the sample questions. |
| `templates/` and `static/quizzes/` | HTML templates, CSS, local fonts, and the JavaScript progress indicator. |

Django reads the submitted option letters and compares them with the correct answers in SQLite. Each correct choice adds one point. The server saves the score and a copy of the answer review with the signed-in student. The submission ID keeps a repeated form POST tied to the same result. A student can open their saved scores through **My results**.

QuizMaster uses its own `.venv`, `.secret_key`, and `db.sqlite3`. The database stores accounts, password hashes, and sessions. The session cookie is `quizmaster_session` and the CSRF cookie is `quizmaster_csrf`. Both use Django's host-only defaults. History timestamps use Asia/Kolkata time.
