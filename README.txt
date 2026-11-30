FIXED NUMBER GUESSING GAME — FLASK

This corrected package restores all original HTML screens and connects the buttons
to the Python Flask backend.

Run locally:
1. Extract this ZIP.
2. Open Anaconda Prompt in the extracted folder (the folder containing app.py).
3. Run: pip install -r requirements.txt
4. Run: python app.py
5. Open: http://127.0.0.1:5000

For Render:
Build command: pip install -r requirements.txt
Start command: gunicorn app:app

Note: leaderboard.json is local file storage. On hosting with temporary files,
scores may not survive restarts. Use persistent storage/database for permanent
online scores. Set a secure SECRET_KEY environment variable before public use.
