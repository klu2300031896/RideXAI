from distance import calculate_distance


def check_constraints(request, vehicle):

    reasons = []

    # -------------------------
    # 1. Capacity Constraint
    # -------------------------

    available_seats = (
        vehicle["capacity"]
        - vehicle["occupied_seats"]
    )

    if available_seats < request["passengers"]:

        reasons.append(
            f"Rejected: Not enough seats. "
            f"Available = {available_seats}, "
            f"Required = {request['passengers']}"
        )

        return False, reasons

    reasons.append(
        "Capacity constraint satisfied"
    )


    # -------------------------
    # 2. Distance / Waiting Constraint
    # -------------------------

    distance = calculate_distance(

        vehicle["current_x"],
        vehicle["current_y"],

        request["pickup_x"],
        request["pickup_y"]
    )

    # Prototype simplification:
    # 1 distance unit = 1 minute travel time

    estimated_time = distance


    if estimated_time > request["max_wait_min"]:

        reasons.append(
            f"Rejected: Vehicle is too far. "
            f"Estimated time = {estimated_time:.2f} min, "
            f"Maximum allowed = "
            f"{request['max_wait_min']} min"
        )

        return False, reasons


    reasons.append(
        f"Distance constraint satisfied "
        f"(distance = {distance:.2f})"
    )


    # -------------------------
    # All Constraints Passed
    # -------------------------

    reasons.append(
        "Vehicle is feasible for this request"
    )

    return True, reasons