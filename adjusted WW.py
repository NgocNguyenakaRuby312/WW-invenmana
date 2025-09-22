import pandas as pd
import numpy as np
import math
from tabulate import tabulate

dataframe1 = pd.read_excel('C:\\Users\\ASUS\\PycharmProjects\\pythonProject1\\datasheet.xlsx')
product = pd.read_excel('C:\\Users\\ASUS\\PycharmProjects\\pythonProject1\\datasheet.xlsx', sheet_name = 0,header=1, usecols ='B').values
demand = pd.read_excel('C:\\Users\\ASUS\\PycharmProjects\\pythonProject1\\datasheet.xlsx',sheet_name = 0,header=1, usecols ='D:O').values
price = pd.read_excel('C:\\Users\\ASUS\\PycharmProjects\\pythonProject1\\datasheet.xlsx',sheet_name = 1,header=1, usecols ='C:N').values
ordering_cost = pd.read_excel('C:\\Users\\ASUS\\PycharmProjects\\pythonProject1\\datasheet.xlsx', sheet_name = 2,header=0, usecols ='C').values
quantity_per_box = pd.read_excel('C:\\Users\\ASUS\\PycharmProjects\\pythonProject1\\datasheet.xlsx', sheet_name = 2,header=0, usecols ='B').values
matrix = dataframe1.values
item = matrix[:,0]
holding_rate = 0.25
holding_cost= [[element * holding_rate for element in row] for row in price] #array[]
period = 12
ordering_cost = [i[0] for i in ordering_cost]
quantity_per_box = [i[0] for i in quantity_per_box]
initial_inventory_on_hand = [[0 for i in range(period)] for j in range (period)]
def sum_of_demand(row,starting_period,ending_period):
    starting_period = max(0,min(starting_period,len(row)-1))
    ending_period = max(0,min(ending_period,len(row)-1))
    selected_items = row[starting_period:ending_period+1]
    total_demand = np.sum(selected_items)
    return total_demand
solutions = []
for row_index, row in enumerate(demand):
    new_matrix = [[0 for i in range(period)] for j in range(period)]
    optimal_cost = [0 for i in range(period)]
    order_point = [0 for i in range(period)]
    optimal_order_quantity = [0 for i in range(period)]
    z=0
    for i in range(period):
        min_cost = float('inf')
        new_index = z
        for j in range(z,i+1):
            cost = 0
            d = sum_of_demand(row,j,i)
            if j == 0:
                cost += ordering_cost[row_index]*math.ceil(d/quantity_per_box[row_index])
                initial_inventory_on_hand[j] = 0
            else:
                cost = optimal_cost[j-1]+ ordering_cost[row_index]*math.ceil(d/quantity_per_box[row_index])
                optimal_order_quantity = math.ceil(d/quantity_per_box[row_index])*quantity_per_box[row_index]
                initial_inventory_on_hand =  optimal_order_quantity - d
            for k in range(j+1,i+1):
                cost += row[k]*(k-j)* holding_cost[row_index][k]
                optimal_order_quantity = math.ceil(d / quantity_per_box[row_index]) * quantity_per_box[row_index]
                initial_inventory_on_hand = optimal_order_quantity - d
            new_matrix[i][j]= cost
            if cost < min_cost:
                new_index = j
                min_cost=cost

        optimal_cost[i]=min_cost
        z= new_index
        order_point[i]=z
    solution_matrix = [0 for i in range(period)]
    current_index = period - 1
    while current_index >= 0:
        for v in range(order_point[current_index], current_index + 1):
            solution_matrix[v] = order_point[current_index]
        current_index = order_point[current_index] - 1

    solutions.append(solution_matrix)
for row_index, row in enumerate(demand):
    periods = [i + 1 for i in range(period)]
    demands = [demand for demand in row]
    solution_matrix = solutions[row_index]
    quantity = [0 for i in range(period)]

    for idx, target_period in enumerate(solution_matrix):
        quantity[target_period] += demands[idx]

    print(f"Item {row_index + 1}: {product[row_index]}")
    print(tabulate([
        ['Period'] + periods,
        ['Demands'] + demands,
        ['Quantity'] + quantity,
        ['Inventory on hand']
    ]))











