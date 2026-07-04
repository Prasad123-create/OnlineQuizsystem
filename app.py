from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "mysecretkey"

# Login Page
@app.route('/')

def home():
    return render_template('login.html')

# Login Check
@app.route('/login', methods=['POST'])
def login():

    username = request.form['username']
    password = request.form['password']

    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM users WHERE username=? AND password=?",
        (username, password)
    )

    user = cursor.fetchone()

    conn.close()

    if user:

        session['username'] = username

        return render_template(
            'home.html',
            username=username
        )

    return "Invalid Username or Password"
# Register Page
@app.route('/register')
def register_page():
    return render_template('register.html')


@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        if username == "" or password == "":
            return "Please enter username and password"

        conn = sqlite3.connect('users.db')
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE username=?",
            (username,)
        )

        existing_user = cursor.fetchone()

        if existing_user:
            conn.close()
            return "Username already registered!"

        cursor.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (username, password)
        )

        conn.commit()
        conn.close()

        return render_template('login.html')

    return render_template('register.html')
# Quiz Page
@app.route('/quiz')
def quiz():
    return render_template('quiz.html')


# Result Page + Save Score
@app.route('/result', methods=['POST'])
def result():

    score = 0

    answers = {
        'q1': 'b',
        'q2': 'a',
        'q3': 'a',
        'q4': 'a',
        'q5': 'a',
        'q6': 'a',
        'q7': 'a',
        'q8': 'b',
        'q9': 'a',
        'q10': 'a',
        'q11': 'a',
        'q12': 'a',
        'q13': 'a',
        'q14': 'a',
        'q15': 'a'
    }

    for question, answer in answers.items():

        if request.form.get(question) == answer:
            score += 1

    # Save score into database

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO scores(username, score) VALUES(?, ?)",
        (session['username'], score)
    )

    conn.commit()
    conn.close()

    return render_template(
        "result.html",
        username=session['username'],
        score=score
    )
    # Logged-in username
    username = session.get('username')

    # Save score to database
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO scores (username, score) VALUES (?, ?)",
        (username, score)
    )

    conn.commit()
    conn.close()

    username = session.get('username')

    return render_template(
    'certificate.html',
    username=username,
    score=score
)
@app.route('/scores')
def scores():

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT score FROM scores WHERE username=?",
        (session['username'],)
    )

    scores = cursor.fetchall()

    conn.close()

    return render_template(
        "scores.html",
        scores=scores
    )
# Logout
@app.route('/logout')
def logout():
    session.clear()
    return render_template('login.html')
@app.route('/leaderboard')
def leaderboard():

    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()

    cursor.execute("""
        SELECT username, MAX(score)
        FROM scores
        GROUP BY username
        ORDER BY MAX(score) DESC
    """)

    data = cursor.fetchall()

    conn.close()

    return render_template(
        'leaderboard.html',
        leaderboard=data
    )
@app.route('/admin')
def admin():

    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()

    # Total Users
    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]

    # Total Quiz Attempts
    cursor.execute("SELECT COUNT(*) FROM scores")
    total_attempts = cursor.fetchone()[0]

    # Highest Score
    cursor.execute("SELECT MAX(score) FROM scores")
    highest_score = cursor.fetchone()[0]

    conn.close()
    return render_template(
        'admin.html',
        total_users=total_users,
        total_attempts=total_attempts,
        highest_score=highest_score
    )
@app.route('/users')
def users():

    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()

    cursor.execute("SELECT id, username FROM users")

    data = cursor.fetchall()

    conn.close()

    return render_template('users.html', users=data)
@app.route('/all_scores')
def all_scores():

    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()

    cursor.execute(
        "SELECT username, score FROM scores ORDER BY score DESC"
    )

    data = cursor.fetchall()

    conn.close()

    return render_template(
        'all_scores.html',
        scores=data
    )
@app.route('/home')
def home_page():
    print(session)

    if 'username' not in session:
        return redirect('/')

    return render_template(
        'home.html',
        username=session['username']
    )

@app.route('/add_question', methods=['GET', 'POST'])
def add_question():

    if request.method == 'POST':

        question = request.form['question']
        option1 = request.form['option1']
        option2 = request.form['option2']
        option3 = request.form['option3']
        answer = request.form['answer']

        conn = sqlite3.connect('quiz.db')
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO questions
            (question, option1, option2, option3, answer)
            VALUES (?, ?, ?, ?, ?)
        """, (question, option1, option2, option3, answer))

        conn.commit()
        conn.close()

        return redirect('/view_questions')

    return render_template('add_question.html')


@app.route('/view_questions')
def view_questions():

    conn = sqlite3.connect('quiz.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM questions")

    questions = cursor.fetchall()

    conn.close()

    return render_template(
        'view_questions.html',
        questions=questions
    )

conn = sqlite3.connect('quiz.db')
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    question TEXT,
    option1 TEXT,
    option2 TEXT,
    option3 TEXT,
    answer TEXT
)
""")

conn.commit()
conn.close()


if __name__ == '__main__':
    app.run(debug=True)