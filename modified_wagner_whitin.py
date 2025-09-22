import pandas as pd
import numpy as np
import math
from tabulate import tabulate

dataframe1 = pd.read_excel('.\\datasheet.xlsx')
product = pd.read_excel('.\\datasheet.xlsx', sheet_name=0, header=1, usecols='B').values
demand = pd.read_excel('.\\datasheet.xlsx', sheet_name=0, header=1, usecols='D:O').values
price = pd.read_excel('.\\datasheet.xlsx', sheet_name=1, header=1, usecols='C:N').values
ordering_cost = pd.read_excel('.\\datasheet.xlsx', sheet_name=2, header=0, usecols='C').values
quantity_per_box = pd.read_excel('.\\datasheet.xlsx', sheet_name=2, header=0, usecols='B').values
matrix = dataframe1.values
item = matrix[:, 0]
holding_rate = 0.0025
holding_cost = [[element * holding_rate for element in row] for row in price]
period = 12
ordering_cost = [i[0] for i in ordering_cost]
quantity_per_box = [i[0] for i in quantity_per_box]
ending_quantities = [[0 for i in range(period)] for j in range(len(demand))]


def sum_of_demand(row, starting_period, ending_period):
    starting_period = max(0, min(starting_period, len(row) - 1))
    ending_period = max(0, min(ending_period, len(row) - 1))
    selected_items = row[starting_period:ending_period + 1]
    total_demand = np.sum(selected_items)
    return total_demand

total_annual_cost = 0
solutions = []
optimal_costs = [[0 for i in range(period)] for j in range(len(demand))]
rounded_matrices = [[[0 for i in range(period)] for j in range(period)] for k in range(len(demand))]
csv_file = open('.\\ww_result.csv', 'w')
for row_index, row in enumerate(demand):
    new_matrix = [[0 for i in range(period)] for j in range(period)]
    optimal_cost = [0 for i in range(period)]
    order_point = [0 for i in range(period)]
    optimal_order_quantity = [0 for i in range(period)]
    z = 0

    for i in range(period):
        if i > 0:
            row[i] -= ending_quantities[row_index][i - 1]
        ending_quantities[row_index][i] = math.ceil(row[i] / quantity_per_box[row_index]) * quantity_per_box[row_index] - row[i]

    for i in range(period):
        min_cost = float('inf')
        new_index = z
        for j in range(z, i + 1):
            cost = 0
            d = sum_of_demand(row, j, i)

            if j == 0:
                cost = ordering_cost[row_index] * math.ceil(d / quantity_per_box[row_index]) + price[row_index][i] * math.ceil(d / quantity_per_box[row_index])*quantity_per_box[row_index]
            else:
                cost = optimal_cost[j - 1] + ordering_cost[row_index] * math.ceil(d / quantity_per_box[row_index]) + price[row_index][i] * math.ceil(d / quantity_per_box[row_index])*quantity_per_box[row_index]
                optimal_order_quantity = math.ceil(d / quantity_per_box[row_index]) * quantity_per_box[row_index]

            for k in range(j + 1, i + 1):
                cost += row[k] * (k - j) * holding_cost[row_index][k]
                optimal_order_quantity = math.ceil(d / quantity_per_box[row_index]) * quantity_per_box[row_index]
            new_matrix[i][j] = cost
            if cost < min_cost:
                new_index = j
                min_cost = cost

        optimal_cost[i] = round(min_cost,2)
        optimal_costs[row_index] = optimal_cost
        z = new_index
        order_point[i] = z
    solution_matrix = [0 for i in range(period)]
    total_annual_cost += optimal_cost[-1]
    current_index = period - 1
    while current_index >= 0:
        for v in range(order_point[current_index], current_index + 1):
            solution_matrix[v] = order_point[current_index]
        current_index = order_point[current_index] - 1

    solutions.append(solution_matrix)

    rounded_matrix = [[round(c, 2) for c in r] for r in new_matrix]
    new_rounded_matrix = [[0 for j in range(period)] for i in range(period)]
    for i in range(period):
        for j in range(period):
            new_rounded_matrix[i][j] = rounded_matrix[j][i]
    rounded_matrices[row_index] = new_rounded_matrix

ending_quantities = [list(map(int, q)) for q in ending_quantities]

for row_index, row in enumerate(demand):
    periods = [i + 1 for i in range(period)]
    demands = [demand for demand in row]
    solution_matrix = solutions[row_index]
    quantity = [0 for i in range(period)]
    ending_quantity = [q for q in ending_quantities[row_index]]
    optimal_cost = [oc for oc in optimal_costs[row_index]]

    for idx, target_period in enumerate(solution_matrix):
        quantity[target_period] += math.ceil(demands[idx] / quantity_per_box[row_index]) * quantity_per_box[row_index]
    print(f"Item {row_index + 1}: {product[row_index]}")
    print("Matrix:")
    print(tabulate(rounded_matrices[row_index], disable_numparse=True))
    print("Result:")
    print(tabulate([
        ['Period'] + periods,
        ['Demands'] + demands,
        ['Quantity'] + quantity,
        ['Ending Quantity'] + ending_quantity,
        ['Optimal Cost'] + optimal_cost
    ],disable_numparse=True))
    csv_content = ''
    csv_content += 'Period,' + ','.join([str(period) for period in periods]) + '\n'
    csv_content += 'Demands,' + ','.join([str(demand) for demand in demands]) + '\n'
    csv_content += 'Quantity,' + ','.join([str(plan) for plan in quantity]) + '\n'
    csv_content += 'Ending Quantity,' + ','.join([str(inv) for inv in ending_quantity]) + '\n'
    csv_content += 'Optimal Cost,' + ','.join([str(cost) for cost in optimal_cost]) + '\n'
    csv_file.write(csv_content)
csv_file.close()
print(str(total_annual_cost))