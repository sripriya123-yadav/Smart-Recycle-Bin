from flask import Flask, render_template, request, redirect, jsonify
import mysql.connector

app = Flask(__name__)

# Database Connection
def get_db_connection():

    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="1234",
        database="recycle_db"
    )

# Home Page
@app.route('/')
def home():
    return render_template('dashboard.html')

# Dashboard Page
@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

# Pickup Page
@app.route('/pickup')
def pickup():
    return render_template('pickup.html')

# Recycler Page
@app.route('/recycler')
def recycler():

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM pickup_requests")

    requests_data = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template(
        'recycler.html',
        requests=requests_data
    )

# Admin Page
@app.route('/admin')
def admin():

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM pickup_requests")

    requests_data = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template(
        'admin.html',
        requests=requests_data
    )

# Add Pickup Request
@app.route('/add_pickup', methods=['POST'])
def add_pickup():

    waste = request.form['waste']
    quantity = request.form['quantity']
    date = request.form['date']
    location = request.form['location']

    db = get_db_connection()
    cursor = db.cursor()

    query = """

    INSERT INTO pickup_requests
    (waste, quantity, date, location, status)

    VALUES (%s, %s, %s, %s, %s)

    """

    values = (
        waste,
        quantity,
        date,
        location,
        'Pending'
    )

    cursor.execute(query, values)

    db.commit()

    cursor.close()
    db.close()

    return redirect('/recycler')

# Accept Request
@app.route('/accept/<int:id>')
def accept(id):

    db = get_db_connection()
    cursor = db.cursor()

    query = """

    UPDATE pickup_requests
    SET status='Accepted'
    WHERE id=%s

    """

    cursor.execute(query, (id,))

    db.commit()

    cursor.close()
    db.close()

    return redirect('/recycler')

# Dynamic Dashboard API
@app.route('/dashboard_data')
def dashboard_data():

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    # Total Requests
    cursor.execute("""

        SELECT COUNT(*) AS total
        FROM pickup_requests

    """)

    total = cursor.fetchone()['total']

    # Status Count
    cursor.execute("""

        SELECT
        status,
        COUNT(*) AS count

        FROM pickup_requests

        GROUP BY status

    """)

    status_data = cursor.fetchall()

    pending = 0
    accepted = 0

    for row in status_data:

        if row['status'] == 'Pending':
            pending = row['count']

        elif row['status'] == 'Accepted':
            accepted = row['count']

    # Waste Types
    cursor.execute("""

        SELECT
        waste,
        COUNT(*) AS count

        FROM pickup_requests

        WHERE waste IS NOT NULL
        AND waste != ''

        GROUP BY waste

    """)

    waste_data = cursor.fetchall()

    waste_labels = []
    waste_counts = []

    for row in waste_data:

        waste_labels.append(row['waste'])
        waste_counts.append(row['count'])

    # Weekly Pickup Trend
    cursor.execute("""

        SELECT
        DAYNAME(date) AS day,
        COUNT(*) AS count

        FROM pickup_requests

        GROUP BY day

    """)

    week_data = cursor.fetchall()

    days = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday"
    ]

    week_counts = [0,0,0,0,0,0,0]

    for row in week_data:

        if row['day'] in days:

            index = days.index(row['day'])
            week_counts[index] = row['count']

    # Recent Requests Table
    cursor.execute("""

        SELECT
        id,
        waste,
        status

        FROM pickup_requests

        ORDER BY id DESC

        LIMIT 5

    """)

    recent_requests = cursor.fetchall()

    cursor.close()
    db.close()

    return jsonify({

        "total": total,
        "pending": pending,
        "accepted": accepted,

        "waste_labels": waste_labels,
        "waste_counts": waste_counts,

        "week_labels": days,
        "week_counts": week_counts,

        "requests": recent_requests

    })

# Run Flask App
if __name__ == '__main__':
    app.run(debug=True)