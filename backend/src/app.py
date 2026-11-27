import os
from functools import wraps

import mysql.connector
from mysql.connector import Error
from flask import Flask, jsonify, request, session, send_from_directory
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash

from matching import find_best_vehicle
from constraints import check_constraints
from distance import calculate_distance

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

FRONTEND_DIR = os.path.join(PROJECT_ROOT, "frontend")
DATA_DIR = os.path.join(PROJECT_ROOT, "backend", "data")

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path="")
app.config.update(
    SECRET_KEY=os.environ.get("RIDEXAI_SECRET_KEY", "change-this-development-secret"),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("RIDEXAI_HTTPS", "0") == "1",
)

# The frontend is served by Flask, so browser requests use the same origin.
CORS(app, supports_credentials=True)


def get_db_connection():
    """Create a MySQL connection using environment settings."""
    return mysql.connector.connect(
        host=os.environ.get("DB_HOST", "localhost"),
        user=os.environ.get("DB_USER", "root"),
        password=os.environ.get("DB_PASSWORD", ""),
        database=os.environ.get("DB_NAME", "ridexai_db"),
        port=int(os.environ.get("DB_PORT", "3306")),
    )


def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return jsonify({"success": False, "message": "Please log in first."}), 401
        return function(*args, **kwargs)
    return wrapper


@app.route("/")
def home():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/api/signup", methods=["POST"])
def signup():
    data = request.get_json(silent=True) or {}
    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))

    if not name or not email or not password:
        return jsonify({"success": False, "message": "Name, email and password are required."}), 400
    if len(name) > 100 or len(email) > 255:
        return jsonify({"success": False, "message": "Name or email is too long."}), 400
    if len(password) < 8:
        return jsonify({"success": False, "message": "Password must contain at least 8 characters."}), 400

    password_hash = generate_password_hash(password)
    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s)",
            (name, email, password_hash),
        )
        connection.commit()
        return jsonify({"success": True, "message": "Account created successfully. You can now sign in."}), 201
    except mysql.connector.IntegrityError:
        return jsonify({"success": False, "message": "An account with this email already exists."}), 409
    except Error as error:
        app.logger.exception("MySQL sign-up error")
        return jsonify({"success": False, "message": "Could not save the account. Check the MySQL connection and database setup."}), 503
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))

    if not email or not password:
        return jsonify({"success": False, "message": "Enter your email and password."}), 400

    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, name, email, password_hash FROM users WHERE email = %s",
            (email,),
        )
        user = cursor.fetchone()

        if not user or not check_password_hash(user["password_hash"], password):
            return jsonify({"success": False, "message": "Invalid email or password."}), 401

        session.clear()
        session["user_id"] = user["id"]
        session["user_name"] = user["name"]
        return jsonify({
            "success": True,
            "message": "Login successful.",
            "user": {"id": user["id"], "name": user["name"], "email": user["email"]},
        })
    except Error:
        app.logger.exception("MySQL login error")
        return jsonify({"success": False, "message": "Could not connect to the account database."}), 503
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@app.route("/api/me", methods=["GET"])
@login_required
def current_user():
    return jsonify({
        "success": True,
        "user": {"id": session["user_id"], "name": session["user_name"]},
    })


@app.route("/api/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"success": True, "message": "Logged out."})


@app.route("/api/requests", methods=["GET"])
@login_required
def get_requests():
    import pandas as pd

    requests_path = os.path.join(DATA_DIR, "requests.csv")
    requests_df = pd.read_csv(requests_path)
    return jsonify(requests_df.to_dict(orient="records"))


@app.route("/api/ride", methods=["POST"])
@login_required
def create_ride():
    data = request.get_json(silent=True) or {}
    try:
        ride_request = {
            "request_id": str(data.get("request_id", "WEB_REQUEST")),
            "pickup_x": float(data["pickup_x"]),
            "pickup_y": float(data["pickup_y"]),
            "dropoff_x": float(data["dropoff_x"]),
            "dropoff_y": float(data["dropoff_y"]),
            "passengers": int(data["passengers"]),
            "max_wait_min": float(data["max_wait_min"]),
        }
    except (KeyError, TypeError, ValueError):
        return jsonify({"success": False, "message": "Ride request contains missing or invalid fields."}), 400

    result = find_best_vehicle(ride_request)
    return jsonify(result)


@app.route("/api/book", methods=["POST"])
@login_required
def book_ride():

    import pandas as pd

    data = request.get_json(silent=True) or {}

    # Validate passenger and vehicle details
    try:
        vehicle_id = str(data["vehicle_id"]).strip()
        passengers = int(data["passengers"])

        ride_request = {
            "request_id": str(data.get("request_id", "WEB_REQUEST")),
            "pickup_x": float(data["pickup_x"]),
            "pickup_y": float(data["pickup_y"]),
            "dropoff_x": float(data["dropoff_x"]),
            "dropoff_y": float(data["dropoff_y"]),
            "passengers": passengers,
            "max_wait_min": float(data["max_wait_min"])
        }

        if not vehicle_id or passengers < 1:
            raise ValueError()

    except (KeyError, TypeError, ValueError):
        return jsonify({
            "success": False,
            "message": "Invalid booking details."
        }), 400

    # Find the selected vehicle in the CSV
    vehicles_path = os.path.join(DATA_DIR, "vehicles.csv")
    vehicles = pd.read_csv(vehicles_path)

    selected = vehicles[
        vehicles["vehicle_id"].astype(str) == vehicle_id
    ]

    if selected.empty:
        return jsonify({
            "success": False,
            "message": "Selected vehicle does not exist."
        }), 404

    vehicle = selected.iloc[0].copy()

    connection = None
    cursor = None
    lock_name = f"ridexai_vehicle_{vehicle_id}"
    lock_acquired = False

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        # Prevent simultaneous bookings of the same vehicle
        cursor.execute(
            "SELECT GET_LOCK(%s, 10) AS lock_status",
            (lock_name,)
        )

        lock_result = cursor.fetchone()

        if not lock_result or lock_result["lock_status"] != 1:
            return jsonify({
                "success": False,
                "message": "Vehicle is busy. Please try again."
            }), 409

        lock_acquired = True

        # Calculate seats already booked
        cursor.execute("""
            SELECT COALESCE(SUM(passengers), 0) AS booked_seats
            FROM bookings
            WHERE vehicle_id = %s
            AND booking_status = 'CONFIRMED'
        """, (vehicle_id,))

        booked_seats = int(cursor.fetchone()["booked_seats"])

        # Include existing bookings in occupied seats
        vehicle["occupied_seats"] = (
            int(vehicle["occupied_seats"]) + booked_seats
        )

        # Recheck all matching constraints
        feasible, reasons = check_constraints(
            ride_request, vehicle
        )

        if not feasible:
            return jsonify({
                "success": False,
                "message": "This vehicle is no longer available.",
                "reasons": reasons
            }), 409

        pickup_distance = calculate_distance(
            vehicle["current_x"],
            vehicle["current_y"],
            ride_request["pickup_x"],
            ride_request["pickup_y"]
        )

        # Save booking for the logged-in passenger
        cursor.execute("""
            INSERT INTO bookings (
                user_id,
                vehicle_id,
                request_id,
                passengers,
                pickup_x,
                pickup_y,
                dropoff_x,
                dropoff_y,
                max_wait_min,
                pickup_distance,
                booking_status
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'CONFIRMED')
        """, (
            session["user_id"],
            vehicle_id,
            ride_request["request_id"],
            passengers,
            ride_request["pickup_x"],
            ride_request["pickup_y"],
            ride_request["dropoff_x"],
            ride_request["dropoff_y"],
            ride_request["max_wait_min"],
            pickup_distance
        ))

        booking_id = cursor.lastrowid
        connection.commit()

        return jsonify({
            "success": True,
            "message": "Booking successful!",
            "booking_id": booking_id,
            "vehicle_id": vehicle_id,
            "passengers": passengers
        }), 201

    except Error:
        if connection and connection.is_connected():
            connection.rollback()

        app.logger.exception("Booking database error")

        return jsonify({
            "success": False,
            "message": "Could not complete the booking."
        }), 503

    
    finally:
        if lock_acquired and cursor:
            try:
                cursor.execute(
                    "SELECT RELEASE_LOCK(%s)",
                    (lock_name,)
                )
                cursor.fetchone()
            except Error:
                app.logger.exception("Could not release vehicle lock")

        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
