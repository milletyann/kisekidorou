import pandas as pd
import numpy as np
from ortools.linear_solver import pywraplp

GROUP_SIZE = 4

# DATA
df = pd.read_csv("choices.csv")

students = list(df.columns)
n = len(students)

W_direct = np.zeros((n, n), dtype=int)

for i, student in enumerate(students):
    for friend in df[student].dropna().values:
        if friend in students:
            j = students.index(friend)
            W_direct[i, j] += 1

W = np.zeros((n, n), dtype=int)
for i in range(n):
    for j in range(n):
        if W_direct[i, j] > 0 and W_direct[j, i] > 0:
            W[i, j] = 2
        else:
            W[i, j] = W_direct[i, j]
            

# ALGO
solver = pywraplp.Solver.CreateSolver("CBC")
n_groups = int(np.ceil(n / GROUP_SIZE))

# create all var names
x = [[solver.BoolVar(f"x_{i}_{g}") for g in range(n_groups)] for i in range(n)]

# 1 student in 1 group max
for i in range(n):
    solver.Add(sum(x[i][g] for g in range(n_groups)) == 1)

# 4 students max in 1 group
for g in range(n_groups):
    solver.Add(sum(x[i][g] for i in range(n)) <= GROUP_SIZE)

# Linearization: Create y variables only for pairs with positive potential weight (saves variables)
y = {}  # dictionary keyed by (i,j,g) for i<j and pair_weight>0
for i in range(n):
    for j in range(i + 1, n):
        pair_weight = W[i, j] + W[j, i]
        if pair_weight > 0:
            for g in range(n_groups):
                y[(i, j, g)] = solver.BoolVar(f"y_{i}_{j}_{g}")
                # link y to x: y <= x_i_g, y <= x_j_g, y >= x_i_g + x_j_g - 1
                solver.Add(y[(i, j, g)] <= x[i][g])
                solver.Add(y[(i, j, g)] <= x[j][g])
                solver.Add(y[(i, j, g)] >= x[i][g] + x[j][g] - 1)

# Objective: maximize sum_{i<j,g} pair_weight * y[i,j,g]
objective = solver.Objective()
for (i, j, g), yvar in y.items():
    pair_weight = W[i, j] + W[j, i]
    objective.SetCoefficient(yvar, float(pair_weight))
    
objective.SetMaximization()

# SOLVE (gpt display style bc Valou is a PE teacher not a programmer)
status = solver.Solve()
if status == pywraplp.Solver.OPTIMAL:
    print("✅ Optimal solution found.")
elif status == pywraplp.Solver.FEASIBLE:
    print("⚠️ Feasible solution found (not proven optimal).")
else:
    raise SystemExit("No solution found.")


# EXTRACT RESULTS
groups = [[] for _ in range(n_groups)]
for i in range(n):
    for g in range(n_groups):
        if x[i][g].solution_value() > 0.5:
            groups[g].append(students[i])

# empty groups -> poubelle
groups = [g for g in groups if g]

# score
def group_score(group):
    idx = [students.index(s) for s in group]
    s = 0
    for a in range(len(idx)):
        for b in range(a + 1, len(idx)):
            i, j = idx[a], idx[b]
            s += W[i, j] + W[j, i]
    return s

# DISPLAY
total_score = sum(group_score(g) for g in groups)
print(f"Total satisfaction score: {total_score}")
for gi, g in enumerate(groups):
    print(f"Group {gi+1} (size {len(g)}), score {group_score(g)}: {g}")