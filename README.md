# Placement Readiness

Welcome to the Placement Readiness project! This is a simple, easy-to-understand web application built with Django, Scikit-Learn, and the Gemini API.

## How it works

1. **Frontend (The UI):** Built with HTML, CSS (Glassmorphism), and JavaScript. Users sign up, enter their skills, and take assessments.
2. **Backend (Django):** The core engine. It manages the database (SQLite), handles user authentication, and coordinates the API calls.
3. **Gemini API:** Instead of storing thousands of questions in a database, Django asks Gemini to generate a fresh 10-question test dynamically.
4. **Machine Learning:** After taking the Aptitude, Core Technical, and Coding tests, a Scikit-Learn `RandomForestClassifier` analyzes the scores and user skills to predict the percentage chance of placement and generate actionable feedback.

## File Structure

- `manage.py`: The command center for running the server (`python manage.py runserver`).
- `train_model.py`: Run this script to train the Machine Learning model and generate `placement_model.joblib`.
- `predictor/`: The main application folder.
  - `models.py`: Database tables (`StudentProfile`, `TestSession`).
  - `views.py`: The middleman. Handles requests, processes tests, runs the ML model, and sends back HTML pages.
  - `urls.py`: Maps web addresses (like `/dashboard`) to the functions in `views.py`.
  - `gemini_test.py`: Connects to Google's Gemini API to generate questions.
  - `templates/`: Contains all the HTML files.
  - `static/`: Contains CSS (`styles.css`) and JavaScript (`main.js`, `assessment.js`).

## Setup Instructions

1. Ensure you have Python installed.
2. Create and activate a virtual environment.
3. Run `pip install -r requirements.txt`.
4. Create a `.env` file in this directory and add `GEMINI_API_KEY=your_key_here`.
5. Run `python manage.py migrate` to create the database.
6. Run `python train_model.py` to build the ML model.
7. Run `python manage.py runserver` to start the app.
