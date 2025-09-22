import pandas as pd
import numpy as np
import math
from tabulate import tabulate
import pygad

dataframe1 = pd.read_excel('.\\datasheet.xlsx')
product = pd.read_excel('.\\datasheet.xlsx', sheet_name=0, header=1, usecols='B').values
demand = pd.read_excel('.\\datasheet.xlsx', sheet_name=0, header=1, usecols='D:O').values
price = pd.read_excel('.\\datasheet.xlsx', sheet_name=1, header=1, usecols='C:N').values
ordering_cost = pd.read_excel('.\\datasheet.xlsx', sheet_name=2, header=0, usecols='C').values
quantity_per_box = pd.read_excel('.\\datasheet.xlsx', sheet_name=2, header=0, usecols='B').values
matrix = dataframe1.values
item = matrix[:, 0]
holding_rate = 0.25
holding_cost = [[element * holding_rate for element in row] for row in price]
period = 12
ordering_cost = [i[0] for i in ordering_cost]
quantity_per_box = [i[0] for i in quantity_per_box]
ending_quantities = [[0 for i in range(period)] for j in range(len(demand))]


def get_total_demands_of_order(solution, demands, order_period):
    relevant_solution = solution[order_period + 1:]
    if 1 in relevant_solution:
        next_order_period = order_period + relevant_solution.index(1) + 1
        relevant_demands = demands[order_period:next_order_period]
    else:
        relevant_demands = demands[order_period:]

    return sum(relevant_demands)


for row_index, row in enumerate(demand):
    periods = [i + 1 for i in range(period)]
    demands = [demand for demand in row]
    item_ordering_cost = ordering_cost[row_index]
    holding_costs = holding_cost[row_index]
    prices = price[row_index]
    item_quantity_per_box = quantity_per_box[row_index]

    for i in range(period):
        if i > 0:
            row[i] -= ending_quantities[row_index][i - 1]
        ending_quantities[row_index][i] = math.ceil(row[i] / quantity_per_box[row_index]) * quantity_per_box[
            row_index] - row[i]

    def analyze_solution(solution):
        solution = [int(s) for s in solution]
        replenishment_plan = []
        begin_inventory = [0 for i in range(period)]
        end_inventory = [0 for i in range(period)]

        order_quantity = math.ceil(
            solution[0] * get_total_demands_of_order(solution, demands,
                                                     0) / item_quantity_per_box) * item_quantity_per_box
        replenishment_plan.append(order_quantity)

        begin_inventory[0] = replenishment_plan[0]
        end_inventory[0] = begin_inventory[0] - demands[0]

        for k in range(1, period):
            order_quantity = math.ceil(
                solution[k] * (get_total_demands_of_order(solution, demands, k) - end_inventory[k - 1]) / item_quantity_per_box) * item_quantity_per_box
            replenishment_plan.append(order_quantity)

            begin_inventory[k] = end_inventory[k - 1] + replenishment_plan[k]
            end_inventory[k] = begin_inventory[k] - demands[k]

        total_order_cost = sum([period_solution * replenishment / item_quantity_per_box for
                                period_solution, replenishment in
                                zip(solution, replenishment_plan)]) * item_ordering_cost
        total_purchase_cost = sum(
            [period_solution * replenishment * period_price for period_solution, replenishment, period_price in
             zip(solution, replenishment_plan, prices)])
        total_holding_cost = sum(
            [end_inv * period_holding_cost for end_inv, period_holding_cost in zip(end_inventory, holding_costs)])

        return replenishment_plan, begin_inventory, end_inventory, total_order_cost, total_purchase_cost, total_holding_cost

    def fitness_function(ga_instance, solution, solution_idx):
        if solution[0] == 0:
            return -float('inf')

        replenishment_plan, begin_inventory, end_inventory, total_order_cost, total_purchase_cost, total_holding_cost = analyze_solution(solution)

        if total_holding_cost < 0 and abs(total_holding_cost) < total_order_cost:
            total_cost = float('inf')
        else:
            total_cost = total_order_cost + total_purchase_cost + total_holding_cost

        # print(f'Solution {solution} has fitness {-total_cost}')
        return -total_cost

    ga_instance = pygad.GA(
        num_generations=200,
        num_parents_mating=60,
        fitness_func=fitness_function,
        sol_per_pop=100,
        parent_selection_type='random',
        num_genes=period,
        crossover_type='two_points',
        crossover_probability=0.75,
        mutation_type='inversion',
        mutation_probability=0.01,
        gene_space=[0, 1],
    )

    ga_instance.run()

    best_solution, best_solution_fitness, best_solution_idx = ga_instance.best_solution()
    best_solution = [int(s) for s in best_solution]

    print(f"Item {row_index + 1}: {product[row_index]}")

    best_replenishment_plan, best_begin_inventory, best_end_inventory, best_total_order_cost, best_total_purchase_cost, best_total_holding_cost = analyze_solution(best_solution)

    print(tabulate([
        ['Period'] + periods,
        ['Demands'] + demands,
        ['Order quantity'] + best_replenishment_plan,
        ['Ending Quantity'] + best_end_inventory,
    ], disable_numparse=True))

    print('Cost components')
    print(f'Ordering cost: {best_total_order_cost:,.2f}')
    print(f'Purchasing cost: {best_total_purchase_cost:,.2f}')
    print(f'Holding cost: {best_total_holding_cost:,.2f}')
    print(f'Total cost: {-best_solution_fitness:,.2f}')
    print('\n')
