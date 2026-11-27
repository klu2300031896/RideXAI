def explain_matching(
    request,
    selected_vehicle,
    selected_distance,
    accepted_vehicles
):

    explanation = {

        "request_id": request.get(
            "request_id",
            "New Request"
        ),

        "selected_vehicle": selected_vehicle,

        "reasons": [

            "Vehicle satisfies the required constraints.",

            f"Pickup distance is "
            f"{selected_distance:.2f} distance units.",

            "It has the shortest pickup distance "
            "among the feasible vehicles."

        ],

        "feasible_vehicle_comparison": [

            {
                "vehicle_id": vehicle_id,
                "distance": round(distance, 2)
            }

            for vehicle_id, distance in accepted_vehicles

        ]

    }

    return explanation