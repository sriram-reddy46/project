from flask import Flask, render_template, request, redirect, session
import sqlite3
import pickle
import numpy as np

app = Flask(__name__)
app.secret_key = "secret123"

# Load ML model
model = pickle.load(open("model.pkl", "rb"))
scaler = pickle.load(open("scaler.pkl", "rb"))


# Create database
def create_db():
    conn = sqlite3.connect("users.db")
    c = conn.cursor()

    # users table
    c.execute("""CREATE TABLE IF NOT EXISTS users(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT,
                password TEXT
                )""")

    # prediction history table
    c.execute("""CREATE TABLE IF NOT EXISTS predictions(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT,
                pregnancies REAL,
                glucose REAL,
                bloodpressure REAL,
                bmi REAL,
                age REAL,
                result TEXT,
                risk REAL
                )""")

    conn.commit()
    conn.close()

create_db()


# Register page
@app.route("/register", methods=["GET","POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("users.db")
        c = conn.cursor()

        c.execute("INSERT INTO users (username,password) VALUES (?,?)",
                  (username,password))

        conn.commit()
        conn.close()

        return redirect("/")

    return render_template("register.html")


# Login page
@app.route("/", methods=["GET","POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("users.db")
        c = conn.cursor()

        c.execute("SELECT * FROM users WHERE username=? AND password=?",
                  (username,password))

        user = c.fetchone()

        conn.close()

        if user:
            session["user"] = username
            return redirect("/predict")

    return render_template("login.html")


# Prediction page
@app.route("/predict", methods=["GET","POST"])
def predict():

    if "user" not in session:
        return redirect("/")

    if request.method == "POST":

        pregnancies = float(request.form["pregnancies"])
        glucose = float(request.form["glucose"])
        bloodpressure = float(request.form["bloodpressure"])
        skinthickness = float(request.form["skinthickness"])
        insulin = float(request.form["insulin"])
        bmi = float(request.form["bmi"])
        dpf = float(request.form["dpf"])
        age = float(request.form["age"])

        features = np.array([[pregnancies, glucose, bloodpressure,
                              skinthickness, insulin, bmi, dpf, age]])

        final = scaler.transform(features)

        prediction = model.predict(final)

        prob = model.predict_proba(final)[0][1]
        risk = round(prob * 100, 2)

        if prediction[0] == 1:
            result = f"⚠️ Diabetes Detected (Risk: {risk}%)"
        else:
            result = f"✅ No Diabetes (Risk: {risk}%)"

        return render_template("index.html", prediction_text=result)

    return render_template("index.html")
    


# Logout
@app.route("/logout")
def logout():

    session.pop("user", None)

    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)

