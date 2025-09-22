import pandas as pd
import numpy as np
import math
from tabulate import tabulate
import random

# Load data from Excel
dataframe1 = pd.read_excel('.\\datasheet.xlsx')
product = pd.read_excel('.\\datasheet.xlsx', sheet_name=0, header=1, usecols='B').values
demand = pd.read_excel('.\\datasheet.xlsx', sheet_name=0, header=1, usecols='D:O').values
price = pd.read_excel('.\\datasheet.xlsx', sheet_name=1, header=0, usecols='C:N').values
ordering_cost = pd.read_excel('.\\datasheet.xlsx', sheet_name=2, header=0, usecols='C').values
quantity_per_box = pd.read_excel('.\\datasheet.xlsx', sheet_name=2, header=0, usecols='B').values

matrix = dataframe1.values
item = matrix[:, 0]
holding_rate = 0.0025
holding_cost = [[element * holding_rate for element in row] for row in price]  # array[] to store holding costs
period = 12
ordering_cost = [i[0] for i in ordering_cost]
quantity_per_box = [i[0] for i in quantity_per_box]

# Fitness function to calculate the total cost (ordering + holding)
def fitness(solution, row, row_index, inventory_start=0):
    total_cost = 0
    inventory = inventory_start  # Initialize inventory at the start

    for i in range(period):
        # Calculate demand for the current period
        d = row[i]

        # If demand is more than available inventory, place an order
        if d > inventory:
            order_qty = d - inventory
            # Calculate ordering cost
            total_cost += ordering_cost[row_index] * math.ceil(order_qty / quantity_per_box[row_index])
            inventory = 0  # All inventory is used up after order
        else:
            order_qty = 0
            inventory -= d  # Reduce inventory by demand

        # Calculate holding cost (holding inventory from previous periods)
        total_cost += inventory * holding_cost[row_index][i]  # Add holding cost for the period

    return total_cost

# Generate initial population of solutions (random chromosomes)
def generate_population(size, period):
    population = []
    for _ in range(size):
        # Generate a random solution (order points for each period)
        chromosome = [random.randint(0, period - 1) for _ in range(period)]

        # Ensure that the first period has a non-zero order quantity (must be >= 1)
        chromosome[0] = random.randint(1, period - 1)  # Ensure first period has a non-zero order

        population.append(chromosome)
    return population

# Tournament selection
def tournament_selection(population, demand, row_index, tournament_size=3):
    tournament = random.sample(population, tournament_size)
    tournament_fitness = [fitness(ind, demand[row_index], row_index) for ind in tournament]
    winner = tournament[np.argmin(tournament_fitness)]  # Select the best solution (min cost)
    return winner

# Crossover (One-point crossover)
def crossover(parent1, parent2):
    crossover_point = random.randint(1, len(parent1) - 1)
    child1 = parent1[:crossover_point] + parent2[crossover_point:]
    child2 = parent2[:crossover_point] + parent1[crossover_point:]

    # Ensure the first period for each child has a non-zero order
    child1[0] = random.randint(1, len(parent1) - 1)
    child2[0] = random.randint(1, len(parent2) - 1)

    return child1, child2

# Mutation (random change in order point)
def mutation(chromosome, mutation_rate=0.1):
    if random.random() < mutation_rate:
        mutation_point = random.randint(0, len(chromosome) - 1)
        chromosome[mutation_point] = random.randint(0, len(chromosome) - 1)

        # Ensure that the first period has a non-zero order quantity
        chromosome[0] = random.randint(1, len(chromosome) - 1)

    return chromosome

# Main Genetic Algorithm function
def genetic_algorithm(demand, population_size=50, generations=100, mutation_rate=0.1, inventory_start=0):
    population = generate_population(population_size, period)
    best_solution = None
    best_cost = float('inf')

    for gen in range(generations):
        new_population = []
        for _ in range(population_size // 2):
            parent1 = tournament_selection(population, demand, row_index=random.randint(0, len(demand) - 1))
            parent2 = tournament_selection(population, demand, row_index=random.randint(0, len(demand) - 1))
            child1, child2 = crossover(parent1, parent2)
            new_population.extend([mutation(child1, mutation_rate), mutation(child2, mutation_rate)])

        # Evaluate new population
        population = new_population
        for ind in population:
            cost = fitness(ind, demand[0], 0, inventory_start)
            if cost < best_cost:
                best_solution = ind
                best_cost = cost

    return best_solution, best_cost

# Running Genetic Algorithm
best_solution, best_cost = genetic_algorithm(demand)

# Extract and print results for all products
total_cost = 0
for row_index, row in enumerate(demand):
    periods = [i + 1 for i in range(period)]
    demands = row
    solution_matrix = best_solution
    quantity = [0 for _ in range(period)]
    inventory = 0  # Initialize inventory for the product
    on_hand_inventory = [0 for _ in range(period)]  # Track on-hand inventory for each period

    # Allocate quantity based on best solution
    for idx, target_period in enumerate(solution_matrix):
        demand_current_period = demands[idx]

        # If inventory is less than demand, we order
        if demand_current_period > inventory:
            order_quantity = demand_current_period - inventory
            quantity[idx] = order_quantity
            inventory += order_quantity - demand_current_period
        else:
            order_quantity = 0
            inventory -= demand_current_period

        # Update on-hand inventory
        on_hand_inventory[idx] = inventory

    # Display results in a table
    print(f"Item {row_index + 1}: {product[row_index]}")
    print(tabulate([['Period'] + periods,
                    ['Demands'] + demands.tolist(),
                    ['Order Quantity'] + quantity,
                    ['On-hand Inventory'] + on_hand_inventory],
                   headers='firstrow', tablefmt='grid'))

    # Calculate total cost for this item
    item_cost = fitness(best_solution, row, row_index, inventory_start=0)
    total_cost += item_cost

    # Display item cost
    print(f"Total Cost for Item {row_index + 1} ({product[row_index]}): {item_cost}\n")

# Display the overall total cost
print(f"\nTotal Cost for all items: {total_cost}")

