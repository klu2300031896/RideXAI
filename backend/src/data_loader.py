import pandas as pd

# Load passenger requests
requests = pd.read_csv("../data/requests.csv")

# Load vehicle information
vehicles = pd.read_csv("../data/vehicles.csv")

print("PASSENGER REQUESTS")
print(requests)

print("\nVEHICLES")
print(vehicles)