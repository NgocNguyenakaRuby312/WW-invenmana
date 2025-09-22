import pandas as pd
import numpy as np
import math

df = pd.read_csv('Input Demand.csv', header=None)
matrix = df.values
Period = 13
sub = matrix[:, 0]
category = np.array(sub)
main = np.delete(matrix, 0, axis=1)
df1 = pd.read_csv('Input Price.csv', header=None)
prices = df1.values
holding_cost_rate = 0.0023
ordering_cost = []
quantity_packs = []
holding_cost = [[element * holding_cost_rate for element in
                 row] for row in prices]
n = 0
for element in category:
    if element == 1:
        value = 4500
        quantity_pack = 24
    elif element == 2:
        value = 5000
        quantity_pack = 24
    else:
        value = 6000
        quantity_pack = 12
    ordering_cost.append(value)
    quantity_packs.append(quantity_pack)


def calculate_sum_in_range(arr, start_index, end_index):
    start_index = max(0, min(start_index, len(arr) - 1))
    end_index = max(0, min(end_index, len(arr) - 1))
    selected_elements = arr[start_index:end_index + 1]
    total_sum = np.sum(selected_elements)
    return total_sum


for row in main:
    demands = row
    schedule = [-1] * Period
    mat = [[0 for i in range(Period)] for j in
           range(Period)]
    z = 0
    optimum_cost = [0] * Period
    for i in range (Period):
        mi = float("inf")
        ind = z
        for j in range(z,i):
            v = 0
            d = calculate_sum_in_range(demands, j, i)
            if j == 0:
                v += ordering_cost[n] * math.ceil(d / quantity_packs[n]) + prices[n][i] * d
            else:
                v = optimum_cost[j-1]+ordering_cost[n] * math.ceil(d / quantity_packs[n]) + prices[n][i] * d
            for k in range(j + 1, i + 1):
                v += demands[k] * (k - j) * holding_cost[n][k]
            mat[i][j] = v
            if v < mi:
                ind = j
                mi = v
        optimum_cost[i] = mi
        z = ind
        schedule[i] = z
    output_matrix = [[0 for i in range(Period)] for j in
                     range(Period)]
    n += 1
    print("Item Index:", n)
    for i in range(Period):
        for j in range(Period):
            output_matrix[i][j] = mat[j][i]
    for i in range(Period):
        print(*output_matrix[i])
    print("Minimum cost for each period:", *optimum_cost)
    prodn_quantity=[0]*Period
    for i in range(Period):
        prodn_quantity[schedule[i]]+=demands[i]
    for i in range(Period):
        print("Production Quantity in period",i+1,"is",prodn_quantity[i])