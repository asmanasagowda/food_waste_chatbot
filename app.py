from flask import Flask, render_template, request, jsonify, redirect
import sqlite3

app = Flask(__name__)

# Create Database
def create_database():

    conn = sqlite3.connect("food.db")

    conn.execute("""
        CREATE TABLE IF NOT EXISTS donors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            food TEXT,
            quantity TEXT,
            category TEXT,
            location TEXT,
            phone TEXT,
            status TEXT DEFAULT 'Available',
            donation_date TEXT DEFAULT CURRENT_TIMESTAMP,
            available_from TEXT,
            available_until TEXT
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS ngos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ngo_name TEXT,
            contact_person TEXT,
            email TEXT,
            phone TEXT,
            location TEXT
        )
    """)
        # Add donation date column to existing database
    cursor = conn.execute("PRAGMA table_info(donors)")
    columns = [column[1] for column in cursor.fetchall()]

    if "donation_date" not in columns:
        conn.execute("""
            ALTER TABLE donors
            ADD COLUMN donation_date TEXT
        """)
        # Add food availability time columns safely
    cursor = conn.execute("PRAGMA table_info(donors)")
    columns = [column[1] for column in cursor.fetchall()]

    if "available_from" not in columns:
        conn.execute("""
            ALTER TABLE donors
            ADD COLUMN available_from TEXT
        """)

    if "available_until" not in columns:
        conn.execute("""
            ALTER TABLE donors
            ADD COLUMN available_until TEXT
        """)    
    conn.commit()
    conn.close()


# Home Page
@app.route("/")
def home():

    conn = sqlite3.connect("food.db")

    donation_count = conn.execute(
        "SELECT COUNT(*) FROM donors"
    ).fetchone()[0]

    ngo_count = conn.execute(
        "SELECT COUNT(*) FROM ngos"
    ).fetchone()[0]

    conn.close()

    return render_template(
        "index.html",
        donation_count=donation_count,
        ngo_count=ngo_count
    )


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/contact")
def contact():
    return render_template("contact.html")


# Chatbot
@app.route("/chat", methods=["POST"])
def chat():

    message = request.json["message"].lower()

    if "hello" in message or "hi" in message:
        reply = "Hello! Welcome to Food Donation Chatbot."

    elif "donate" in message:
        reply = "You can register your food donation."

    elif "ngo" in message:
        reply = "NGOs can register and view food donations."

    elif "food" in message:
        reply = "We connect food donors with NGOs."

    elif "rice" in message:
        reply = "Rice donation is available."

    else:
        reply = "Sorry, I didn't understand."

    return jsonify({"reply": reply})


# Donor Registration
@app.route("/donor", methods=["GET", "POST"])
def donor():

    if request.method == "POST":

        name = request.form["name"]
        food = request.form["food"]
        quantity = request.form["quantity"]
        category = request.form["category"]
        location = request.form["location"]
        phone = request.form["phone"]
        available_from = request.form["available_from"]
        available_until = request.form["available_until"]

        conn = sqlite3.connect("food.db")

        conn.execute("""
            INSERT INTO donors
            (name, food, quantity, category, location, phone,
             status, donation_date, available_from, available_until)
            VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP, ?, ?)
        """, (
            name,
            food,
            quantity,
            category,
            location,
            phone,
            "Available",
            available_from,
            available_until
        ))


        conn.commit()
        conn.close()

        return """
        <h2>Food Donation Registered Successfully!</h2>

        <a href='/donations'>View Donations</a>

        <br><br>

        <a href='/'>Back to Home</a>
        """

    return render_template("donor.html")


# View Donations
# View Donations
@app.route("/donations")
def donations():

    location = request.args.get("location", "")
    food = request.args.get("food", "")

    conn = sqlite3.connect("food.db")

    if location and food:

        cursor = conn.execute("""
           SELECT id, name, food, quantity, category,
       location, status, donation_date,
       available_from, available_until
            FROM donors
            WHERE location LIKE ?
            AND food LIKE ?
        """, (
            '%' + location + '%',
            '%' + food + '%'
        ))

    elif location:

        cursor = conn.execute("""
            SELECT id, name, food, quantity, category,
                   location, status, donation_date
            FROM donors
            WHERE location LIKE ?
        """, (
            '%' + location + '%',
        ))

    elif food:

        cursor = conn.execute("""
            SELECT id, name, food, quantity, category,
                   location, status, donation_date
            FROM donors
            WHERE food LIKE ?
        """, (
            '%' + food + '%',
        ))

    else:

        cursor = conn.execute("""
    SELECT id, name, food, quantity, category,
           location, status, donation_date,
           available_from, available_until
    FROM donors
""")

    donors = cursor.fetchall()

    conn.close()

    return render_template(
        "donations.html",
        donors=donors
    )


# Delete Donation
@app.route("/delete_donation/<int:id>")
def delete_donation(id):

    conn = sqlite3.connect("food.db")

    conn.execute(
        "DELETE FROM donors WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/donations")


# Collect Donation
@app.route("/collect_donation/<int:id>")
def collect_donation(id):

    conn = sqlite3.connect("food.db")

    conn.execute(
        "UPDATE donors SET status='Collected' WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/donations")


# NGO Registration
@app.route("/register_ngo", methods=["GET", "POST"])
def register_ngo():

    if request.method == "POST":

        ngo_name = request.form["ngo_name"]
        contact_person = request.form["contact_person"]
        email = request.form["email"]
        phone = request.form["phone"]
        location = request.form["location"]

        conn = sqlite3.connect("food.db")

        conn.execute("""
            INSERT INTO ngos
            (ngo_name, contact_person,
             email, phone, location)
            VALUES (?, ?, ?, ?, ?)
        """, (
            ngo_name,
            contact_person,
            email,
            phone,
            location
        ))

        conn.commit()
        conn.close()

        return """
        <h2>NGO Registered Successfully!</h2>

        <a href='/ngos'>View Registered NGOs</a>

        <br><br>

        <a href='/'>Back to Home</a>
        """

    return render_template("ngo.html")


# View NGOs
@app.route("/ngos")
def ngos():

    conn = sqlite3.connect("food.db")

    cursor = conn.execute("""
        SELECT id,
               ngo_name,
               contact_person,
               email,
               phone,
               location
        FROM ngos
    """)

    ngos = cursor.fetchall()

    conn.close()

    return render_template(
        "ngos.html",
        ngos=ngos
    )


# Delete NGO
@app.route("/delete_ngo/<int:id>")
def delete_ngo(id):

    conn = sqlite3.connect("food.db")

    conn.execute(
        "DELETE FROM ngos WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/ngos")

# Admin Dashboard
@app.route("/admin")
def admin():

    conn = sqlite3.connect("food.db")

    total_donations = conn.execute(
        "SELECT COUNT(*) FROM donors"
    ).fetchone()[0]

    total_ngos = conn.execute(
        "SELECT COUNT(*) FROM ngos"
    ).fetchone()[0]

    available = conn.execute(
        "SELECT COUNT(*) FROM donors WHERE status='Available'"
    ).fetchone()[0]

    collected = conn.execute(
        "SELECT COUNT(*) FROM donors WHERE status='Collected'"
    ).fetchone()[0]

    conn.close()

    return render_template(
        "admin.html",
        total_donations=total_donations,
        total_ngos=total_ngos,
        available=available,
        collected=collected
    )
if __name__ == "__main__":
    create_database()
    app.run(debug=True)