from flask import Flask, render_template, request, redirect, make_response
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
import csv

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///study.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class StudySession(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    goal = db.Column(db.String(200), nullable=False)
    subject = db.Column(db.String(100), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

def generate_tip(goal):
    goal = goal.lower()
    if "math" in goal or "problem" in goal:
        return "Practice problems regularly, and review your mistakes."
    elif "chapter" in goal:
        return "Summarize each section in your own words after reading."
    elif "revise" in goal:
        return "Use active recall instead of passive reading."
    else:
        return "Keep your session focused. Avoid multitasking!"

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        goal = request.form["goal"]
        subject = request.form["subject"]
        session = StudySession(goal=goal, subject=subject)
        db.session.add(session)
        db.session.commit()

        tip = generate_tip(goal)
        return f"""
        <h2>📝 Goal Saved!</h2>
        <p><b>Subject:</b> {subject}</p>
        <p><b>Goal:</b> {goal}</p>
        <p><b>AI Tip:</b> {tip}</p>
        <p><a href='/'>Add Another</a> | <a href='/history'>View History</a></p>
        """
    return render_template("index.html")

@app.route("/history")
def history():
    sessions = StudySession.query.order_by(StudySession.timestamp.desc()).all()
    dates = sorted({s.timestamp.date() for s in sessions})
    streak = 0
    if dates:
        streak = 1
        for i in range(len(dates)-1, 0, -1):
            if (dates[i] - dates[i-1]) == timedelta(days=1):
                streak += 1
            else:
                break
    return render_template("history.html", sessions=sessions, streak=streak)

@app.route("/pomodoro")
def pomodoro():
    tip = "Tip: Break your session into subtopics and review summaries."
    session = StudySession(goal="Pomodoro Session", subject="General")
    db.session.add(session)
    db.session.commit()

    return f"""
    <h2>🍅 Pomodoro Session Started</h2>
    <p>This simulates a 25-minute study session.</p>
    <p><b>{tip}</b></p>
    <p><a href='/history'>View Session History</a></p>
    """

@app.route("/export")
def export_csv():
    sessions = StudySession.query.all()

    def generate():
        data = [['ID', 'Subject', 'Goal', 'Timestamp']]
        for s in sessions:
            data.append([s.id, s.subject, s.goal, s.timestamp.strftime('%Y-%m-%d %H:%M')])
        output = []
        for row in data:
            output.append(",".join(f'"{str(i)}"' for i in row))
        return "\n".join(output)

    csv_data = generate()
    response = make_response(csv_data)
    response.headers["Content-Disposition"] = "attachment; filename=sessions.csv"
    response.headers["Content-type"] = "text/csv"
    return response

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
