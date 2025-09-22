import numpy as np
from itertools import chain
import math
import random


# Function to calculate the Haversine distance between two points
def haversine_distance(lat1, lon1, lat2, lon2):
    R = 6371.0  # Earth radius in kilometers
    # Convert degrees to radians
    lat1_rad = math.radians(lat1)
    lon1_rad = math.radians(lon1)
    lat2_rad = math.radians(lat2)
    lon2_rad = math.radians(lon2)
    # Differences
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    # Haversine formula
    a = (math.sin(dlat / 2) ** 2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    distance = R * c
    return distance


# Input data
depot_latitude = [11.1194808]
depot_longitude = [106.6921893]
depot_capacity = [0]
depot_id = [0]

customer_longitude = [106.8132632, 106.6872794, 106.6787985, 106.7116267, 106.7216462, 106.7768493, 106.6932593,
                      106.7741656,
                      106.7343438, 106.7029507, 106.6675722, 106.7155945, 106.5045895, 106.6671023, 106.6861884,
                      106.8708052,
                      106.6703566, 106.6549999, 106.7034085, 106.8217206]

customer_latitude = [10.9595979, 10.9630678, 11.0444367, 10.9325585, 10.8278312, 10.8684073, 10.7960583, 10.8479567,
                     10.8640464,
                     10.8126403, 10.9643891, 10.8326952, 10.9592909, 10.9840556, 10.7675167, 10.9487513, 10.8438025,
                     10.7694068,
                     10.7481577, 10.9609104]

customer_demand = [5, 5, 7, 8, 10, 5, 6, 6, 7, 5, 5, 7, 7, 7, 6, 8, 7, 8, 7, 5]

#customer_longitude = customer_longitude[:33]
#customer_latitude = customer_latitude[:33]
#customer_demand = customer_demand[:33]
print(sum(customer_demand))
print(customer_demand)


customer_id = np.arange(1, len(customer_longitude) + 1)
customer_coords = list(zip(customer_latitude, customer_longitude))

# Initialize lists
depot = []
customers = []


# Define depots, customers, and charging stations with their coordinates
def add_stat(location_list, location_ids, latitudes, longitudes, demands):
    for location_id, lat, lon, dem in zip(location_ids, latitudes, longitudes, demands):
        location_list.append({'id': location_id, 'lati': lat, 'long': lon, 'delivery unit': dem})


# Add component factor to Input data to the lists
add_stat(depot, depot_id, depot_latitude, depot_longitude, depot_capacity)
add_stat(customers, customer_id, customer_latitude, customer_longitude, customer_demand)

# K-Means cluster
import numpy as np


# Function to convert lat/lon to Euclidean coordinates
def lat_lon_to_euclidean(lat, lon):
    R = 6371  # Radius of the Earth in kilometers
    x = R * np.radians(lon) * np.cos(np.radians(lat))
    y = R * np.radians(lat)
    return x, y


# Convert all coordinates to Euclidean coordinates
cus_eu_coords = np.array(
    [lat_lon_to_euclidean(lat, lon) for lat, lon in zip(customer_latitude, customer_longitude)])
dep_eu_coords = np.array([lat_lon_to_euclidean(depot_latitude[0], depot_longitude[0])])
all_coords = np.vstack((dep_eu_coords, cus_eu_coords))

# K-Means cluster
import numpy as np
from sklearn.cluster import KMeans

# Number of clusters
num_big_clus = 2 # Adjust

kmeans_dep_cus = KMeans(n_clusters=num_big_clus, random_state=42)

bg_clus_labels = kmeans_dep_cus.fit_predict(all_coords)
centroids = kmeans_dep_cus.cluster_centers_

bg_clus_labels = bg_clus_labels[1:]

prnt_lables = []
for sluc in bg_clus_labels:
    prnt_lables.append(sluc + 1)
print(prnt_lables)
print()

# Print which customers belong to which cluster
for bg_clus_idx in range(num_big_clus):
    print(f"Cluster {bg_clus_idx}:")
    cluster_customers = np.where(bg_clus_labels == bg_clus_idx)[0]
    print(f"  Customer : {cluster_customers + 1}")
    print()


# Function to convert Euclidean coordinates back to lat/lon
def euclidean_to_lat_lon(x, y):
    R = 6371  # Radius of the Earth in kilometers
    lat = np.degrees(y / R)
    R_lat = R * np.cos(np.radians(lat))
    lon = np.degrees(x / R_lat)
    return lat, lon


# Convert centroids from Euclidean coordinates back to lat/lon
centroid_lat_lon = [euclidean_to_lat_lon(centroid[0], centroid[1]) for centroid in centroids]

# Separate latitudes and longitudes into two different arrays
chrgng_stati_lati, chrgng_stati_long = zip(*centroid_lat_lon)

# K-Means generated data
charging_stations = []
charging_station_latitude = np.array(chrgng_stati_lati)
charging_station_longitude = np.array(chrgng_stati_long)
charging_station_demand = [0] * len(charging_station_longitude)
charging_station_id = np.arange(len(customer_longitude) + 1,
                                len(customer_longitude) + len(charging_station_longitude) + 1)

# Add component factor to K-Means generated data to the lists
add_stat(charging_stations, charging_station_id, charging_station_latitude, charging_station_longitude,
         charging_station_demand)

# Combine the lists
vertices = list(chain(depot, customers, charging_stations))
vertice_id = list(chain(depot_id, customer_id, charging_station_id))
vertice_longitude = list(chain(depot_longitude, customer_longitude, charging_station_longitude))
vertice_latitude = list(chain(depot_latitude, customer_latitude, charging_station_latitude))
vertice_demand = list(chain(depot_capacity, customer_demand, charging_station_demand))

# Adding component factors to types of locations
add_stat(vertices, vertice_id, vertice_latitude, vertice_longitude, vertice_demand)

# Print the converted centroids as latitude and longitude (Charging Stations)
print("Charging Stations (centroid) coordinates (in latitude and longitude):")
for i, station in enumerate(charging_stations):
    print(f"  Charging Station {i + 1}: Latitude: {station['lati']}, Longitude: {station['long']}")
print()

# Initialize an empty list to store distance lists
distance_lists = []

# Compute distances
for i in range(len(vertices)):
    distances_from_i = []  # List to hold distances from location i
    for j in range(len(vertices)):
        dist = haversine_distance(
            vertices[i]['lati'], vertices[i]['long'], vertices[j]['lati'], vertices[j]['long'])
        distances_from_i.append(dist)
    distance_lists.append(distances_from_i)

# Convert the list of lists into a numpy array (distance matrix)
distance_matrix = np.array(distance_lists)

# Define indices for each location type
depot_indices = range(len(depot))
customer_indices = range(len(depot), len(depot) + len(customers))
charging_station_indices = range(len(depot) + len(customers), len(depot) + len(customers) + len(charging_stations))
vertice_indices = range(0, len(depot) + len(customers) + len(charging_stations))

# Extract distance matrices
depot_to_customers = distance_matrix[depot_indices][:, customer_indices]
customers_to_customers = distance_matrix[customer_indices][:, customer_indices]
customers_to_charging_stations = distance_matrix[customer_indices][:, charging_station_indices]
charging_stations_to_customers = distance_matrix[charging_station_indices][:, customer_indices]
customers_to_depot = distance_matrix[customer_indices][:, depot_indices]
charging_stations_to_depot = distance_matrix[charging_station_indices][:, depot_indices]
vertices_to_vertices = distance_matrix[vertice_indices][:, vertice_indices]


# chiều ĐI: DEP-CUS 1x100
def dist_dep_to_cus(customer_index):
    col_index = customer_index - 1  # For 0-based indexing
    output = depot_to_customers[0, col_index]
    return output


# Initialize distance array DEP-CUS
dep_to_cus = np.zeros((len(depot_id), len(customer_id)))
for i in customer_id:
    dep_to_cus[:, i - customer_id[0]] = dist_dep_to_cus(i)


# For purpose of 1st routing
def dep_to_routed_cus(cus_index_to):
    output = dep_to_cus[0, cus_index_to - customer_id[0]]
    return output


# chiều ĐI: CUS-CUS 100x100
def dist_cus_to_cus(customer_index):
    row_index = customer_index - 1  # For 0-based indexing
    output = customers_to_customers[row_index]
    return output


# Initialize distance array CUS-CUS
cus_to_cus = np.zeros((len(customer_id), len(customer_id)))
for i in customer_id:
    cus_to_cus[i - customer_id[0], :] = dist_cus_to_cus(i)


# For purpose of 1st routing
def cus_to_routed_cus(cus_index_from, cus_index_to):
    output = cus_to_cus[cus_index_from - customer_id[0], cus_index_to - customer_id[0]]
    return output


# chiều ĐI: CUS-CHARG 100x2
def dist_cus_to_charg(customer_index):
    # Find the row index of the specific customer
    row_index = customer_index - 1  # For 0-based indexing
    output = customers_to_charging_stations[row_index]
    return output


# Initialize distance array CUS-CHARG
cus_to_charg = np.zeros((len(customer_id), len(charging_station_id)))
for i in customer_id:
    cus_to_charg[i - customer_id[0], :] = dist_cus_to_charg(i)


# For purpose of 2nd routing
def cus_to_assigned_charg(customer_index):
    # Find the cluster assigned to the customer
    cluster = bg_clus_labels[customer_index - 1]
    output = cus_to_charg[customer_index - 1, cluster]
    return output


# Compute and print distances for each customer
for customer_index in customer_id:
    distance = cus_to_assigned_charg(customer_index)
    cluster = bg_clus_labels[customer_index - 1] + len(customer_id) + len(depot_id)
    print(f"Cus #{customer_index} to CS #{cluster}: {distance} km")
print()


# chiều ĐI: CHARG-CUS 2x100
def dist_charg_to_cus(charg_index):
    # Find the row index of the specific charging station
    row_index = charg_index - charging_station_id[0]
    output = charging_stations_to_customers[row_index]
    return output


# Initialize distance array CHARG-CUS
charg_to_cus = np.zeros((len(charging_station_id), len(customer_id)))
for i in charging_station_id:
    charg_to_cus[i - charging_station_id[0], :] = dist_charg_to_cus(i)


# For purpose of 2nd routing
def charg_to_assigned_cus(charg_index, cus_index):
    a = charging_station_id
    b = customer_id
    loc_id_to_row_index = {loc_id: index for index, loc_id in enumerate(vid for vid in vertice_id if vid in a)}
    row_index = loc_id_to_row_index[charg_index]
    loc_id_to_col_index = {loc_id: index for index, loc_id in enumerate(vid for vid in vertice_id if vid in b)}
    col_index = loc_id_to_col_index[cus_index]
    output = charg_to_cus[row_index, col_index]
    return output


# chiều VỀ: CHARG-DEP 2x1
def dist_charg_to_dep(charg_index):
    row_index = charg_index - charging_station_id[0]
    output = charging_stations_to_depot[row_index]
    return output


# Initialize distance array CHARG-DEP
charg_to_dep = np.zeros((len(charging_station_id), len(depot_id)))
for i in charging_station_id:
    charg_to_dep[i - charging_station_id[0], :] = dist_charg_to_dep(i)


# For purpose of 2nd routing
def charg_to_routed_dep(charg_index):
    a = charging_station_id
    loc_id_to_row_index = {loc_id: index for index, loc_id in enumerate(vid for vid in vertice_id if vid in a)}
    row_index = loc_id_to_row_index[charg_index]
    col_index = 0
    output = charg_to_dep[row_index, col_index]
    return output


# chiều VỀ: CUS-DEP 100x1
def dist_cus_to_dep(customer_index):
    row_index = customer_index - 1
    output = customers_to_depot[row_index, 0]
    return output


# Initialize distance array CUS-DEP
cus_to_dep = np.zeros((len(customer_id), len(depot_id)))
for i in customer_id:
    cus_to_dep[i - customer_id[0], :] = dist_cus_to_dep(i)


# For purpose of 1st routing
def cus_to_routed_dep(cus_index_from):
    output = cus_to_dep[cus_index_from - customer_id[0], 0]
    return output


# chiều ĐI: VERT-VERT ALLxALL
def dist_vert_to_vert(vert_index):
    row_index = vert_index
    output = vertices_to_vertices[row_index]
    return output


# Initialize distance array CUS-CUS
vert_to_vert = np.zeros((len(vertice_id), len(vertice_id)))
for i in range(0, len(vertice_id)):
    vert_to_vert[i, :] = dist_vert_to_vert(i)


# For purpose of 1st routing
def vert_to_routed_vert(vert_index_from, vert_index_to):
    output = vert_to_vert[vert_index_from, vert_index_to]
    return output


vert_dist = [[0 for _ in range(len(vertice_id))] for _ in range(len(vertice_id))]

for y in range(len(vertice_id)):
    for z in range(len(vertice_id)):
        vert_dist[y][z] = vert_to_routed_vert(y, z)

vert_dist = ["[" + ", ".join(f"{val:.0f}" for val in row) + "]," for row in vert_dist]

# Save to file
with open("vert_dist_2D.txt", "w") as f:
    f.write("\n".join(vert_dist))


def kc(b):
    total_distance = 0
    for i in range(0, len(b) - 1):
        total_distance += distance_matrix[b[i], b[i + 1]]
    return total_distance


# Extract the Euclidean coordinates for the specific route
def get_route_coordinates(route, euclidean_coords):
    return np.array([euclidean_coords[loc_id] for loc_id in route])


# Extract coordinates for depot, customers, and charging stations
depot_eu = lat_lon_to_euclidean(depot_latitude, depot_longitude)
customer_eu = lat_lon_to_euclidean(customer_latitude, customer_longitude)
charging_station_eu = lat_lon_to_euclidean(charging_station_latitude, charging_station_longitude)
all_eu = np.array([lat_lon_to_euclidean(lat, lon) for lat, lon in zip(vertice_latitude, vertice_longitude)])


# Function to calculate the total distance of a route
def total_route_distance(route):
    total_distance = 0

    # Start at the depot, then visit next customer
    cus_id_to = route[1]
    total_distance += dep_to_routed_cus(cus_id_to)  # From depot to first customer

    # From latest customer, continue its journey
    for i in range(len(route) - 1):
        cus_id_1 = route[i]
        cus_id_2 = route[i + 1]
        total_distance += cus_to_routed_cus(cus_id_1, cus_id_2)  # Between customers

    # From last customer back to the depot
    cus_id_from = route[-1]
    total_distance += cus_to_routed_dep(cus_id_from) # From last customer back to depot

    return total_distance

# Generate an initial solution using a greedy nearest neighbor approach
def initial_route(customers):
    route = [0]  # Start from the depot
    remaining_customers = customers[1:]  # Exclude depot from customers list

    current_location = 0  # Start from depot
    while remaining_customers:
        if current_location != 0:
            next_customer = min(remaining_customers, key=lambda cus: cus_to_routed_cus(current_location, cus))
        else:
            next_customer = min(remaining_customers, key=lambda cus: dep_to_routed_cus(cus))
        route.append(next_customer)
        remaining_customers.remove(next_customer)
        current_location = next_customer

    route.append(0)  # Return to the depot
    return route

# Swap two customers in the route (a neighborhood operator)
def two_opt(route):
    new_route = route[:]
    id_1, id_2 = random.sample(range(1, len(route) - 1), 2)  # Don't swap depot (index 0 and last)
    new_route[id_1], new_route[id_2] = new_route[id_2], new_route[id_1]
    return new_route

# Apply Variable Neighborhood Search (VNS) algorithm
def vns_1(customers, max_iterations=len(customer_id) + len(customer_id)):
    # Step 1: Generate an initial solution
    current_route = initial_route(customers)
    current_distance = total_route_distance(current_route)

    # Step 2: Explore a new neighborhood by swapping two customers
    iteration = 0
    while iteration < max_iterations:
        # 2.1 Shaking: Apply random neighborhood structure (e.g., 2-opt swap)
        new_route = two_opt(current_route)
        # Local Search: Check the new route's total distance
        new_distance = total_route_distance(new_route)

        # 2.2 Move or Not: If the new route is better, accept it
        if new_distance < current_distance:
            current_route = new_route
            current_distance = new_distance

        iteration += 1  # Move to the next iteration if no improvement

    return current_route, current_distance


np.random.seed(42)
# Define parameters and coordinates
battery_capacity_kWh = 30  # kWh Adjust
battery_consumption_rate_kWh_per_km = 0.3  # kWh/km Adjust

# Function to print the battery state along the route
def vns_2(route):

    i = 0
    last_position = route[i]  # Start at the depot
    max_distance = battery_capacity_kWh / battery_consumption_rate_kWh_per_km  # Maximum distance the battery can cover
    battery_state = max_distance  # Initial battery state in km
    travel = 0

    bate_stat = []
    stat = (battery_state/max_distance) * 100
    bate_stat.append(stat)

    i = 1
    while i < len(route)-1:
        current_position = route[i]
        distance = distance_matrix[last_position, current_position]
        battery_state -= distance  # Directly subtract the distance traveled from the
        upper = max_distance * .1  # Customize
        lower = max_distance * .08  # Customize

        next_position = route[route.index(current_position) + 1]
        distance_2 = distance_matrix[next_position, current_position] + lower

        stat = (battery_state/max_distance) * 100
        bate_stat.append(stat)

        # Check if battery state is within the recharge range
        if battery_state < distance_2:
            # Find nearest charging station dynamically
            nearest_station = bg_clus_labels[current_position - 1] + len(customer_id) + len(depot_id)
            distance_to_station = cus_to_assigned_charg(next_position)

            if next_position in depot_id:
                charged_distance = distance_matrix[nearest_station, next_position] + upper
            else:
                charged_distance = kc(route[route.index(next_position):]) + distance_to_station + upper
            compare = [charged_distance, max_distance]
            battery_state = min(compare)  # Enough recharging

            stat = (battery_state/max_distance) * 100
            bate_stat.append(stat)

            # Insert the charging station index into the route
            route.insert(i + 1, nearest_station)
            i += 1  # Skip to the next customer after the charging station

            # Assume the route from the charging station continues directly
            last_position = nearest_station
        else:
            last_position = current_position


        i += 1

    # Return to the depot
    i = -1
    return_to_depot_distance = distance_matrix[last_position, route[i]]
    battery_state -= return_to_depot_distance

    stat = (battery_state/max_distance) * 100
    bate_stat.append(stat)

    return route, travel, bate_stat  # Return the route array as it was passed in


# Function to create smaller clusters within a big cluster
#K-Means cluster
import numpy as np
from sklearn.cluster import KMeans


def create_smaller_clusters(cluster_customers, cluster_demands, max_customers):
    vehicle_capacity = 180  # Adjust vehicle's capacity

    # Calculate the initial number of sub-clusters based on both constraints
    num_smaller_clusters_by_capacity = int(math.ceil(sum(cluster_demands) / vehicle_capacity))
    num_smaller_clusters_by_customers = int(math.ceil(len(cluster_customers) / max_customers))
    num_smaller_clusters = max(num_smaller_clusters_by_capacity, num_smaller_clusters_by_customers)

    # Perform initial clustering using KMeans
    kmeans = KMeans(n_clusters=num_smaller_clusters, n_init=10, random_state=42)
    smaller_clusters = kmeans.fit_predict(cluster_customers)

    # Initialize demand sums and customer counts for each sub-cluster
    demand_sum_per_cluster = [0] * num_smaller_clusters
    customer_count_per_cluster = [0] * num_smaller_clusters

    # Initial demand and count assignment
    for i, cluster_id in enumerate(smaller_clusters):
        if cluster_id < num_smaller_clusters:  # Ensure valid index
            demand_sum_per_cluster[cluster_id] += cluster_demands[i]
            customer_count_per_cluster[cluster_id] += 1

    # Reassign customers to satisfy capacity and customer count constraints
    reassigned = True
    while reassigned:
        reassigned = False
        for i, cluster_id in enumerate(smaller_clusters):
            # If the demand sum or customer count exceeds limits, try reassignment
            if (demand_sum_per_cluster[cluster_id] > vehicle_capacity or
                    customer_count_per_cluster[cluster_id] > max_customers):
                # Try to reassign customer to a new cluster
                for new_cluster_id in range(num_smaller_clusters):
                    if (demand_sum_per_cluster[new_cluster_id] + cluster_demands[i] <= vehicle_capacity and
                            customer_count_per_cluster[new_cluster_id] < max_customers):
                        # Reassign customer to the new cluster
                        smaller_clusters[i] = new_cluster_id
                        demand_sum_per_cluster[new_cluster_id] += cluster_demands[i]
                        customer_count_per_cluster[new_cluster_id] += 1

                        # Update the original cluster's demand and count
                        demand_sum_per_cluster[cluster_id] -= cluster_demands[i]
                        customer_count_per_cluster[cluster_id] -= 1

                        reassigned = True
                        break  # Exit the inner loop to start reassignment check again

            # Ensure no cluster exceeds `max_customers` after reassignment
            if customer_count_per_cluster[cluster_id] > max_customers:
                for new_cluster_id in range(num_smaller_clusters):
                    if customer_count_per_cluster[new_cluster_id] < max_customers:
                        # Find a customer to move
                        for j, other_cluster_id in enumerate(smaller_clusters):
                            if other_cluster_id == cluster_id:
                                smaller_clusters[j] = new_cluster_id
                                customer_count_per_cluster[cluster_id] -= 1
                                customer_count_per_cluster[new_cluster_id] += 1
                                demand_sum_per_cluster[new_cluster_id] += cluster_demands[j]
                                demand_sum_per_cluster[cluster_id] -= cluster_demands[j]
                                reassigned = True
                                break
                        if reassigned:
                            break

    # Ensure clusters meet the demand and customer count constraints
    return smaller_clusters, demand_sum_per_cluster


def calculate_travel_time(distance, speed_kmh):
    return distance / speed_kmh  # Time in hours


# Time window
from datetime import datetime, timedelta  # Adjust parameters về tốc độ, thgian ở mỗi vert cho phần sort sau

# Constants
speed_kmh = 30  # speed in km/h
load_time = 1  # Customize
service_time = 5  # Customize
# Calculate travel time between points in hours


# Initialize a dictionary to store results for each prpsd_no_smll_clus value for each big cluster
results = {}

# Iterate over each big cluster
for big_cluster_idx in range(num_big_clus):
    # Get the customers in the current big cluster
    cluster_customers_idx = np.where(bg_clus_labels == big_cluster_idx)[0]
    cluster_customers_coords = cus_eu_coords[cluster_customers_idx] #Chỗ này qy ra từ tọa độ cus mà trg cus_eu_coords cus đầu tiên đã đếm từ #0
    cluster_demands = [customer_demand[i] for i in cluster_customers_idx]

    # Initialize a dictionary to store results for different prpsd_no_smll_clus for this big cluster
    big_cluster_results = {}

    # Iterate over prpsd_no_smll_clus from 1 to the number of customers in the current big cluster
    for prpsd_no_smll_clus in range(6, len(cluster_customers_idx) +1 ):
        all_route_vns = []
        all_time_log = []
        cost = 0
        total_distance_sum = 0
        num_route = 0

        # To store details of smaller clusters
        big_clusters_info = []
        smaller_clusters_info = []

        # Create smaller clusters
        smll_clus_labels, dema_sums_smll_clus = create_smaller_clusters(cluster_customers_coords, cluster_demands,
                                                                        prpsd_no_smll_clus)

        # Save smaller clusters' information
        big_clusters_info.append({
            'big_cluster_idx': big_cluster_idx,
            'small_cluster_customer': smll_clus_labels,
            'small_cluster_demand': dema_sums_smll_clus
        })

        # Output the results for each smaller cluster and apply VNS
        for smll_clus_idx in range(max(smll_clus_labels) + 1):

            smaller_cluster_customers = np.where(smll_clus_labels == smll_clus_idx)[0]
            smaller_cluster_customers_idx = [cluster_customers_idx[idx] + 1 for idx in smaller_cluster_customers]
            route_customers = [0] + smaller_cluster_customers_idx  # Include depot (0)
            smaller_demand = sum([customer_demand[i - 1] for i in smaller_cluster_customers_idx])
            cac_dema = [customer_demand[i - 1] for i in smaller_cluster_customers_idx]

            count_cus = len(smaller_cluster_customers_idx)

            # Apply VNS 1 to the smaller cluster
            optimal_route_vns_1, travel_vns_1 = vns_1(route_customers)
            distance_vns_1 = kc(optimal_route_vns_1)

            # Apply VNS 2 to the smaller cluster in need of charging
            optimal_route_vns_2, travel_vns_2, status = vns_2(optimal_route_vns_1)
            distance_vns_2 = kc(optimal_route_vns_2)
            all_route_vns.append((big_cluster_idx, smll_clus_idx, optimal_route_vns_2, status))

            # Save smaller clusters' information
            smaller_clusters_info.append({
                'big_cluster_id': big_cluster_idx,
                'small_cluster_id': smll_clus_idx,
                'customers_id': smaller_cluster_customers_idx,
                'vehicle_route': optimal_route_vns_2,
                'demands': smaller_demand,
                'number': count_cus ,
                'dema' : cac_dema
            })


        # Calculate the total cost
        max_route_length = max(
            len(route_vns_2) for big_cluster_idx, smll_clus_idx, route_vns_2, stat in all_route_vns)

        delivery_array = np.zeros((len(all_route_vns), max_route_length), dtype=int)

        for i, (big_cluster_idx, smll_clus_idx, route_vns_2, stat) in enumerate(all_route_vns):
            delivery_array[i, :len(route_vns_2)] = route_vns_2

        # Sum up the distances
        for i, (big_cluster_idx, smll_clus_idx, route_vns_2, stat) in enumerate(all_route_vns):
            a = delivery_array[i, :]
            distance = kc(a)
            total_distance_sum += distance

        delivery_array = np.zeros((len(all_route_vns), max_route_length), dtype=int)


        # Operating cost in 2 VNS
        travel_cost_vnd_per_km = 0.025  # kWh/km Adjust
        operation_cost_vnd_per_vehicle = 38000  # vnd/route Adjust
        setup_cost_vnd_per_station = 0  # vnd/charging_num (at depot + at station) Adjust

        # Calculate number of routes
        num_route = len(all_route_vns)
        # Final cost calculation
        cost += (total_distance_sum * travel_cost_vnd_per_km +
                 num_route * operation_cost_vnd_per_vehicle +
                 setup_cost_vnd_per_station * len(charging_station_id))

        # Time-tracking all routes
        for i, (big_cluster_idx, smll_clus_idx, route_vns_2, stat) in enumerate(all_route_vns):
            # Initialize the variables
            location_depot = route_vns_2[0]
            location_current = route_vns_2[0]
            status_depot = stat[0]
            status_before = stat[0]
            # Initialize the current time and time log (already includes the starting point at the depot)
            maxi = battery_capacity_kWh / battery_consumption_rate_kWh_per_km

            time_current = datetime.strptime('08:00', '%H:%M')
            cumulative_time_offset = 0  # Tracks the time offset in "days" as multiples of 2400
            # Log the start time as an integer (e.g., 800 for 08:00)
            time_log = [800]  # Only store the time as an integer (start at 08:00)

            # Track time through the route
            for j in range(1, len(route_vns_2)):
                # Get energy status in the route
                status_current = stat[j]
                status_before = stat[j - 1]

                # Get current and next location in the route
                loca_nxt = route_vns_2[j]
                loca_curr = route_vns_2[j - 1]

                # Distance between the current and next location
                distance_to_next = distance_matrix[loca_curr, loca_nxt]

                # Calculate travel time to the next location
                travel_time_hours = calculate_travel_time(distance_to_next, speed_kmh)
                travel_time_minutes = math.ceil(travel_time_hours * 60)  # Convert hours to minutes

                # Add travel time to current time (arrival at the next location)
                time_current += timedelta(minutes=travel_time_minutes)

                # Calculate the new "time log" value with cumulative offset
                new_time_log_value = int(time_current.strftime('%H%M')) + cumulative_time_offset
                if new_time_log_value >= 2400:  # Roll over to the next day
                    cumulative_time_offset += 2400
                    new_time_log_value += 2400 - int(time_current.strftime('%H%M'))

                # Append the updated time log value
                time_log.append(new_time_log_value)

                # If the next location is a customer, add stop time based on demand
                if loca_nxt in customer_id:
                    stop_time_minutes = load_time * vertice_demand[loca_nxt] + service_time
                    time_current += timedelta(minutes=stop_time_minutes)
                else:
                    if loca_nxt in charging_station_id:
                        r_e = abs(float(status_before - (cus_to_assigned_charg(loca_curr) / maxi)))

                        c_e = (abs(float(status_current - r_e)) / 100) * maxi

                        stop_time_minutes = (1 / 1.2) * c_e

                        time_current += timedelta(minutes=stop_time_minutes)  # Account for stop time but don't log it

            # Store the plain time log array
            all_time_log.append(time_log)

        # Store results for this big cluster and prpsd_no_smll_clus value
        big_cluster_results[prpsd_no_smll_clus] = {
            'all_route_vns': all_route_vns,
            'no_cus': prpsd_no_smll_clus,
            'no_vehi': num_route,
            'cost': cost,
            'small_infor': smaller_clusters_info,
            'big_infor': big_clusters_info,
            'time_track': all_time_log
        }

    # Filter results to exclude entries with time_track values greater than 2100
    filtered_big_cluster_results = {
        key: value
        for key, value in big_cluster_results.items()
        if all(all(log < 2100 for log in time_log) for time_log in value['time_track'])  # Customize
    }

    # Find the optimal prpsd_no_smll_clus for this big cluster
    min_cost_entry = min(filtered_big_cluster_results.items(), key=lambda item: item[1]['cost'])
    chosen, details_with_min_cost = min_cost_entry
    results[big_cluster_idx] = big_cluster_results[chosen]

# Output the optimal prpsd_no_smll_clus, the corresponding minimum cost, and details of smaller clusters
gia = 0
xe = 0

for k in results:
    cluster_result = results[k]  # Access the dictionary for the current cluster
    print(f"\nOptimal minimum customers per sub-cluster within cluster {k}: {cluster_result['no_cus']}")
    print(f"Number of vehicles travel in cluster {k}: {cluster_result['no_vehi']}")
    print(f"Minimum cost for processing cluster {k}: {cluster_result['cost']:.2f} VND")
    gia += cluster_result['cost']
    xe += cluster_result['no_vehi']
print(f"\nTotal cost : {gia:.2f} VND"
      f"\nTotal of number of vehicles in use : {xe}\n")

#Output the smaller cluster's detail and tracking routes
vehi = 0
for k in results:
    cluster_result = results[k]
    small = cluster_result['small_infor']
    time_status = cluster_result['all_route_vns']
    vehi = vehi

    for (cluster, (cluster_num, smaller_cluster_num, route_vns_2, stat)) in zip(small, time_status):

        sequence = " -> ".join(map(str, cluster['vehicle_route']))

        vehi += 1
        print(f"\nBig Cluster: {cluster['big_cluster_id']}, "
              f"Small Cluster: {cluster['small_cluster_id']}, "
              f"Sum of demands: {cluster['demands']}, "
              f"Number of customers: {cluster['number']}"
              f"\n Customers: {cluster['customers_id']}, "
              f"\n Các demand : {cluster['dema']}"
              f"\n Vehicle {vehi}'s Route: {sequence}"
              f"\nTime window electric vehicle {vehi} travels in Big {cluster['big_cluster_id']} Small {cluster['small_cluster_id']}"
              )

        location_depot = route_vns_2[0]
        location_current = route_vns_2[0]
        time_current = datetime.strptime('08:00', '%H:%M')
        status_depot = stat[0]
        status_before = stat[0]
        # Initialize the current time and time log (already includes the starting point at the depot)
        mixa = battery_capacity_kWh / battery_consumption_rate_kWh_per_km
        time_log = [(location_depot, location_current, status_depot, status_before,
                     time_current.strftime('%H:%M'))]  # Log the start at

        # Track time through the route
        for j in range(1, len(route_vns_2)):

            # Get energy status in the route
            status_current = stat[j]
            status_before = stat[j - 1]

            # Get current and next location in the route
            loca_nxt = route_vns_2[j]
            loca_curr = route_vns_2[j - 1]

            # Distance between the current and next location
            distance_to_next = distance_matrix[loca_curr, loca_nxt]

            # Calculate travel time to the next location
            travel_time_hours = calculate_travel_time(distance_to_next, speed_kmh)
            travel_time_minutes = math.ceil(travel_time_hours * 60)  # Convert hours to minutes

            # Add travel time to current time (arrival at the next location)
            time_current += timedelta(minutes=travel_time_minutes)

            time_log.append(
                (loca_nxt, loca_curr, status_current, status_before, time_current.strftime('%H:%M')))

            # If next_location is a customer, add stop time based on demand
            if loca_nxt in customer_id:
                stop_time_minutes = load_time * vertice_demand[loca_nxt] + service_time
                time_current += timedelta(minutes=stop_time_minutes)  # Account for stop time but don't log it

            else:
                if loca_nxt in charging_station_id:
                    r_e = abs(status_before - (cus_to_assigned_charg(loca_curr) / mixa))
                    c_e = (abs(status_current - r_e) / 100) * mixa
                    stop_time_minutes = (1 / 1.2) * c_e
                    time_current += timedelta(minutes=stop_time_minutes)  # Account for stop time but don't log it

                else:
                    stop_time_minutes = 0
                    time_current += timedelta(minutes=stop_time_minutes)  # Account for stop time but don't log it

        # Display the time log (arrival times only)
        for i, (point_curr, point_befo, stat_curr, stat_befo, time) in enumerate(time_log):
            if point_curr in charging_station_id:
                battery = abs(stat_befo - (cus_to_assigned_charg(point_befo) / mixa))
                charging = abs(((stat_curr - battery) / 100) * mixa)
                s_t_m = (1 / 1.2) * charging
                print(f' Arrive at station {point_curr} at {time} with remaining battery: {battery:.2f}% '
                      f'and get battery recharged to: {stat_curr:.2f}%.')
                print(f'    It takes {s_t_m:.4f} minutes to be recharged in order to continue its journey.')
            else:
                print(f' Arrived at vertice {point_curr} at {time} with remaining battery: {stat_curr:.2f}% ')

# Plot all cluster on same graph
import matplotlib.pyplot as plt

# Plotting all customers divided into big clusters

print(f"\nGenerating big clusters ")

plt.figure(figsize=(12, 10))

# Generate a color map with a unique color for each cluster
clrs = ['r', 'g', 'k', 'g', 'm', 'y', 'c', '#FF6347', '#4682B4']

# Keep track of already used colors and markers
used_clrs = []

# Plot customers with custom colors
for cluster_num in range(num_big_clus):
    cluster_indices = np.where(bg_clus_labels == cluster_num)[0]
    cluster_clrs = clrs[cluster_num % len(clrs)]

    # Ensure unique color by skipping used colors
    while cluster_clrs in used_clrs:
        cluster_num += 1
        cluster_clrs = clrs[cluster_num % len(clrs)]

    used_clrs.append(cluster_clrs)

    plt.scatter(cus_eu_coords[cluster_indices, 0],
                cus_eu_coords[cluster_indices, 1],
                c=cluster_clrs, marker='o', s=15, edgecolor='k',
                label=f'Cluster {cluster_num}')

# Plot cluster centroids
plt.scatter(centroids[:, 0], centroids[:, 1], c='red', marker='x', s=200, label='Centroids')

# Plot the depot
plt.scatter(dep_eu_coords[:, 0], dep_eu_coords[:, 1], c='blue', marker='D', s=250, label='Depot')

# Annotate customer indices
for idx, (x, y) in enumerate(cus_eu_coords):
    plt.text(x, y, str(customer_id[idx]), fontsize=9, ha='right', color='black')

plt.title('K-Means Clustering of Customers')
plt.xlabel('X Coordinate (Euclidean)')
plt.ylabel('Y Coordinate (Euclidean)')
plt.legend()
plt.grid(True)
plt.show()

# Plotting each smaller cluster within big clusters
colors = ['b', 'g', 'r', 'c', 'm', 'y', 'k', '#FF6347',
          '#4682B4', '#2E8B57', '#8A2BE2', '#D2691E',
          '#DA70D6', '#EE82EE', '#7FFF00', '#FF4500', '#8B4513',
          '#00CED1', '#FFD700', '#40E0D0', '#1E90FF', '#A52A2A',
          'lime', 'teal', 'purple', 'orange', 'navy', 'crimson']  # Colors for different clusters
markers = ['o', 's', '^', 'P', '*', 'D', 'H', '>', '<',
           'v', 'X', '|', '_', '+', 'x', '1', '2', '3', '4',
           '8', 'p', 'h', '.', ',',
           'd', 'T', 'U', 'W', 'Z', 'a', 'b']  # Markers for different clusters

# Keep track of already used colors and markers
used_colors = []
used_markers = []

plt.figure(figsize=(14, 12))

f = -1
for k in results:
    cluster_result = results[k]
    big = cluster_result['big_infor']

    f += 1
    # Iterate over each big cluster
    for bg in big:

        cluster_customers_idx = np.where(bg_clus_labels == bg['big_cluster_idx'])[0]
        cluster_customers_coords = cus_eu_coords[cluster_customers_idx]
        smaller_clusters, demand_sums = bg['small_cluster_customer'], bg['small_cluster_demand']

        print(f"\nGenerating smaller clusters within Big Cluster {bg['big_cluster_idx']}: ")

        # Plot the smaller clusters
        for cus_no_smll_clus in range(int(max(smaller_clusters)) + 1):  # Iterate over the indices of smaller clusters
            smaller_cluster_customers = np.where(smaller_clusters == cus_no_smll_clus)[0]
            cluster_color = colors[cus_no_smll_clus % len(colors)]
            cluster_marker = markers[cus_no_smll_clus % len(markers)]

            # Ensure unique color and marker for each smaller cluster
            while cluster_color in used_colors:
                cluster_color = colors[(colors.index(cluster_color) + 1) % len(colors)]
            while cluster_marker in used_markers:
                cluster_marker = markers[(markers.index(cluster_marker) + 1) % len(markers)]

            used_colors.append(cluster_color)
            used_markers.append(cluster_marker)

            plt.scatter(
                cluster_customers_coords[smaller_cluster_customers, 0],
                cluster_customers_coords[smaller_cluster_customers, 1],
                c=cluster_color, marker=cluster_marker, s=40, edgecolor='k',
                label=f'Cluster {f}.{cus_no_smll_clus} (Demand: {demand_sums[cus_no_smll_clus]})')

# Plot cluster centroids
plt.scatter(centroids[:, 0], centroids[:, 1], c='red', marker='x', s=200, label='Cluster Centroids')

# Plot the depot
plt.scatter(dep_eu_coords[:, 0], dep_eu_coords[:, 1], c='blue', marker='D', s=250, label='Depot')

plt.title('K-Means Clustering of Customers with Smaller Clusters')
plt.xlabel('X Coordinate (Euclidean)')
plt.ylabel('Y Coordinate (Euclidean)')
plt.legend(loc='best')
plt.grid(True)
plt.show()

# Plot each route
# Define colors for different locations
depot_color = 'red'
customer_color = 'blue'
charging_station_color = 'green'
route_color = 'purple'

hive = 0
for k in results:
    cluster_result = results[k]
    small = cluster_result['small_infor']
    print(small)
    for each_route in small:

        distance_small_clus = kc(each_route['vehicle_route'])
        # Plot only the customers in the current route
        routed_customer_indices = each_route['vehicle_route'][1:-1]
        routed_customer_coords = all_eu[routed_customer_indices]

        # Initialize graph
        plt.figure(figsize=(12, 8))

        # Plot depots
        plt.scatter(depot_eu[0], depot_eu[1], color=depot_color, label='Depot', s=100, marker='o')

        # Plot customers and annotate their indices
        plt.scatter(
            routed_customer_coords[:, 0], routed_customer_coords[:, 1],
            color=customer_color, label='Routed Customer', s=50, marker='x')
        for idx, (x, y) in zip(routed_customer_indices, routed_customer_coords):
            plt.text(x, y, str(idx), fontsize=10, color='black', ha='center', va='bottom')

        # Plot charging stations
        plt.scatter(charging_station_eu[0], charging_station_eu[1], color=charging_station_color,
                    label='Charging Station', s=75, marker='s')

        # Plot the route
        # Get the coordinates for the optimal route
        route_line_vns_2 = get_route_coordinates(each_route['vehicle_route'], all_eu)
        plt.plot(route_line_vns_2[:, 0], route_line_vns_2[:, 1], color=route_color, linestyle='-', linewidth=1.5,
                 marker='o', markersize=6, label='Vehicle')

        # Add labels and legend
        hive += 1
        # Labeling
        plt.xlabel('X (Euclidean)')
        plt.ylabel('Y (Euclidean)')
        plt.title(
            f'Route for Vehicle {hive} in Big Cluster {each_route['big_cluster_id']} Smaller Cluster {each_route['small_cluster_id']}'
            f'( Total travelling distance : {distance_small_clus:.4f} km )')
        plt.legend()
        plt.grid(True)
        plt.show()

# Initialize the figure
plt.figure(figsize=(15, 10))

# Plot depots
plt.scatter(depot_eu[0], depot_eu[1], color=depot_color, label='Depot', s=100, marker='o')

# Plot customers
plt.scatter(customer_eu[0], customer_eu[1], color=customer_color, label='Customer', s=50, marker='x')

# Plot charging stations
plt.scatter(charging_station_eu[0], charging_station_eu[1], color=charging_station_color, label='Charging Station',
            s=95, marker='s')

vihe = 0
for k in results:
    cluster_result = results[k]
    small = cluster_result['small_infor']
    vihe = vihe
    # Iterate over each big cluster for all routing
    for route_idx, all_route in enumerate(small):
        # Get the coordinates for the current route
        route_line_vns_2 = get_route_coordinates(all_route['vehicle_route'], all_eu)

        vihe += 1
        # Plot the route with unique color for each route (optional)
        plt.plot(route_line_vns_2[:, 0], route_line_vns_2[:, 1], linestyle='-', linewidth=1.2, marker='o', markersize=3,
                 label=f'Vehicle {vihe}')

# Add labels and legend for VNS2 plot
plt.xlabel('X (Euclidean)')
plt.ylabel('Y (Euclidean)')
plt.title('Routes for All Clusters and Sub-clusters ')
plt.legend()
plt.grid(True)
plt.show()
