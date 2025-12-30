from flask import Flask, request, jsonify
import sqlite3
from datetime import date

app = Flask(__name__)

def db():
    return sqlite3.connect("attendance.db")

# ===== LOGIN =====
@app.route("/login", methods=["POST"])
def login():
    d = request.json
    con = db()
    cur = con.cursor()
    cur.execute("SELECT id, role, streak, points FROM users WHERE email=? AND password=?",
                (d["email"], d["password"]))
    user = cur.fetchone()
    con.close()
    if user:
        return jsonify({"user_id": user[0], "role": user[1], "streak": user[2], "points": user[3]})
    return jsonify({"error": "Invalid credentials"}), 401

# ===== MARK ATTENDANCE =====
@app.route("/attendance/mark", methods=["POST"])
def mark():
    d = request.json
    today = str(date.today())
    con = db()
    cur = con.cursor()
    cur.execute("INSERT INTO attendance (user_id, date, status) VALUES (?,?,?)",
                (d["user_id"], today, d["status"]))
    
    # Update streak & points
    cur.execute("SELECT streak, points FROM users WHERE id=?", (d["user_id"],))
    streak, points = cur.fetchone()
    if d["status"] == 1:
        streak += 1
        points += 10
        if streak == 5: points += 50
        if streak == 10: points += 100
    else:
        streak = 0
    cur.execute("UPDATE users SET streak=?, points=? WHERE id=?", (streak, points, d["user_id"]))
    con.commit()
    con.close()
    return jsonify({"streak": streak, "points": points})

# ===== ATTENDANCE HISTORY =====
@app.route("/attendance/history/<int:user_id>")
def attendance_history(user_id):
    con = db()
    cur = con.cursor()
    cur.execute("SELECT date, status FROM attendance WHERE user_id=? ORDER BY date DESC", (user_id,))
    data = cur.fetchall()
    con.close()
    return jsonify(data)

# ===== MONTHLY REPORT =====
@app.route("/attendance/monthly/<int:user_id>/<month>")
def monthly(user_id, month):
    con = db()
    cur = con.cursor()
    cur.execute("SELECT status FROM attendance WHERE user_id=? AND date LIKE ?", (user_id, f"{month}%"))
    data = cur.fetchall()
    con.close()
    present = sum(1 for x in data if x[0] == 1)
    return jsonify({"present": present, "total": len(data)})

# ===== LEADERBOARD =====
@app.route("/leaderboard")
def leaderboard():
    con = db()
    cur = con.cursor()
    cur.execute("SELECT name, points, streak FROM users WHERE role='student' ORDER BY points DESC")
    data = cur.fetchall()
    con.close()
    return jsonify(data)

# ===== CHAT =====
@app.route("/chat/send", methods=["POST"])
def send_chat():
    d = request.json
    con = db()
    cur = con.cursor()
    cur.execute("INSERT INTO class_chat (user_id, message) VALUES (?,?)", (d["user_id"], d["message"]))
    con.commit()
    con.close()
    return jsonify({"status": "sent"})

@app.route("/chat/messages")
def get_chat():
    con = db()
    cur = con.cursor()
    cur.execute("""
        SELECT users.name, message, timestamp
        FROM class_chat
        JOIN users ON users.id = class_chat.user_id
        ORDER BY timestamp ASC
    """)
    data = cur.fetchall()
    con.close()
    return jsonify(data)

# ===== ATTENDANCE PREDICTION =====
@app.route("/attendance/predict/<int:user_id>")
def predict_attendance(user_id):
    con = db()
    cur = con.cursor()
    cur.execute("SELECT COUNT(*) FROM attendance WHERE user_id=?", (user_id,))
    total = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM attendance WHERE user_id=? AND status=1", (user_id,))
    present = cur.fetchone()[0]
    cur.execute("SELECT streak FROM users WHERE id=?", (user_id,))
    streak = cur.fetchone()[0]
    con.close()
    if total == 0:
        return jsonify({"prediction": "Not enough data"})
    percent = (present/total)*100
    if percent >= 85 and streak >= 7:
        result = "High chance of regular attendance"
    elif percent >= 60:
        result = "Medium chance – needs improvement"
    else:
        result = "Low chance – attendance at risk"
    return jsonify({"attendance_percentage": round(percent,2), "streak": streak, "prediction": result})

if __name__ == "__main__":
    app.run(debug=True)
