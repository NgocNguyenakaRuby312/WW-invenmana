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
def total_demand(S,d,i):
    order = 1
    total_value  = 0
    a = i
    for m in range(a+1,period):
        order *= (1 - S[m])
        total_value += order * d[m]
def fitness_function(solution):
    optimal_order_quantity = 0
    for j in range(period):
        optimal_order_quantity = solution[j] * demand[j] + solution[j]


