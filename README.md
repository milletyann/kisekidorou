# STUDENTS GROUP CREATION

### Parameters

- `GROUP_SIZE` : number of student in each group (constant across all groups).

`n_groups` is the number of groups overall, it can be parameterized as well but this idea is maximal completion so it's computed depending on `GROUP_SIZE` and the number of students in the csv file.

### Imports

- pandas
- numpy
- ortools

### Use

Put the students choices in a table saved as a csv file:

| student1 | student2 | student3 | student4 | student5 |
| -------- | -------- | -------- | -------- | -------- |
| student3 | student5 | student5 | student2 | student3 |
| student5 | student1 | student4 | student7 | student1 |
| student6 | student4 | student8 | student6 | student4 |

Make sure that each variable is written exactly the same across all its appearences in the table.

Make your table file name match the path in algo.py.

Run in a terminal:

```python3
python3 algo.py
```
