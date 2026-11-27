# import pandas as pd
# import os

# from constraints import check_constraints
# from distance import calculate_distance
# from explain import explain_matching


# # Find the backend folder
# BASE_DIR = os.path.dirname(
#     os.path.dirname(
#         os.path.abspath(__file__)
#     )
# )

# # Load vehicle dataset
# vehicles_path = os.path.join(
#     BASE_DIR,
#     "data",
#     "vehicles.csv"
# )

# vehicles = pd.read_csv(vehicles_path)

# def find_best_vehicle(request):

#     accepted_vehicles = []
#     rejected_vehicles = []

#     # Check every vehicle
#     for _, vehicle in vehicles.iterrows():

#         result, reasons = check_constraints(
#             request,
#             vehicle
#         )

#         if result:

#             # Calculate pickup distance
#             distance = calculate_distance(
#                 vehicle["current_x"],
#                 vehicle["current_y"],
#                 request["pickup_x"],
#                 request["pickup_y"]
#             )

#             accepted_vehicles.append({
#                 "vehicle_id": vehicle["vehicle_id"],
#                 "distance": distance
#             })

#         else:

#             rejected_vehicles.append({
#                 "vehicle_id": vehicle["vehicle_id"],
#                 "reasons": reasons
#             })


#     # --------------------------------
#     # NO VEHICLE FOUND
#     # --------------------------------

#     if not accepted_vehicles:

#         return {
#             "success": False,
#             "message": "No vehicle can serve this request.",
#             "selected_vehicle": None,
#             "accepted_vehicles": [],
#             "rejected_vehicles": rejected_vehicles
#         }


#     # --------------------------------
#     # GREEDY MATCHING
#     # --------------------------------

#     selected_vehicle = min(
#         accepted_vehicles,
#         key=lambda x: x["distance"]
#     )


#     selected_vehicle_id = selected_vehicle["vehicle_id"]
#     selected_distance = selected_vehicle["distance"]


#     # --------------------------------
#     # EXPLAINABILITY
#     # --------------------------------

#     explanation = explain_matching(
#         request,
#         selected_vehicle_id,
#         selected_distance,
#         [
#             (
#                 vehicle["vehicle_id"],
#                 vehicle["distance"]
#             )
#             for vehicle in accepted_vehicles
#         ]
#     )


#     # --------------------------------
#     # RETURN RESULT TO BACKEND
#     # --------------------------------

#     return {

#         "success": True,

#         "message": "Vehicle successfully assigned.",

#         "selected_vehicle": selected_vehicle_id,

#         "pickup_distance": round(
#             selected_distance,
#             2
#         ),

#         "accepted_vehicles": accepted_vehicles,

#         "rejected_vehicles": rejected_vehicles,

#         "explanation": explanation

#     }





import pandas as pd
import os
import mysql.connector

from constraints import check_constraints
from distance import calculate_distance
from explain import explain_matching


BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

vehicles_path = os.path.join(
    BASE_DIR, "data", "vehicles.csv"
)


def get_db_connection():
    return mysql.connector.connect(
        host=os.environ.get("DB_HOST", "localhost"),
        user=os.environ.get("DB_USER", "root"),
        password=os.environ.get("DB_PASSWORD", ""),
        database=os.environ.get("DB_NAME", "ridexai_db"),
        port=int(os.environ.get("DB_PORT", "3306"))
    )


def find_best_vehicle(request):

    # Load the latest vehicle data
    vehicles = pd.read_csv(vehicles_path)

    # Read confirmed bookings from MySQL
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT vehicle_id,
                   COALESCE(SUM(passengers), 0) AS booked_seats
            FROM bookings
            WHERE booking_status = 'CONFIRMED'
            GROUP BY vehicle_id
        """)

        booking_data = cursor.fetchall()

    finally:
        cursor.close()
        connection.close()

    booked_seats = {
        row["vehicle_id"]: int(row["booked_seats"])
        for row in booking_data
    }

    accepted_vehicles = []
    rejected_vehicles = []

    for _, vehicle in vehicles.iterrows():

        vehicle = vehicle.copy()

        # Include passengers from confirmed bookings
        vehicle["occupied_seats"] += booked_seats.get(
            vehicle["vehicle_id"], 0
        )

        result, reasons = check_constraints(
            request, vehicle
        )

        if result:

            distance = calculate_distance(
                vehicle["current_x"],
                vehicle["current_y"],
                request["pickup_x"],
                request["pickup_y"]
            )

            accepted_vehicles.append({
                "vehicle_id": vehicle["vehicle_id"],
                "distance": distance
            })

        else:

            rejected_vehicles.append({
                "vehicle_id": vehicle["vehicle_id"],
                "reasons": reasons
            })

    if not accepted_vehicles:

        return {
            "success": False,
            "message": "No vehicle can serve this request.",
            "selected_vehicle": None,
            "accepted_vehicles": [],
            "rejected_vehicles": rejected_vehicles
        }

    selected_vehicle = min(
        accepted_vehicles,
        key=lambda x: x["distance"]
    )

    selected_vehicle_id = selected_vehicle["vehicle_id"]
    selected_distance = selected_vehicle["distance"]

    explanation = explain_matching(
        request,
        selected_vehicle_id,
        selected_distance,
        [
            (vehicle["vehicle_id"], vehicle["distance"])
            for vehicle in accepted_vehicles
        ]
    )

    return {
        "success": True,
        "message": "Feasible vehicles found.",
        "selected_vehicle": selected_vehicle_id,
        "pickup_distance": round(selected_distance, 2),
        "accepted_vehicles": accepted_vehicles,
        "rejected_vehicles": rejected_vehicles,
        "explanation": explanation
    }
