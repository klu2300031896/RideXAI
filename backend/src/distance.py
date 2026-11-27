import math


def calculate_distance(x1, y1, x2, y2):
    distance = math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
    return distance


# Test
vehicle_x = 1
vehicle_y = 3

pickup_x = 2
pickup_y = 3

distance = calculate_distance(
    vehicle_x,
    vehicle_y,
    pickup_x,
    pickup_y
)

print("Distance:", distance)