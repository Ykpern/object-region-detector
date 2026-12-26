from connected_components import regions
assert regions([[1, 1, 0, 1], [1, 0, 0, 1]]) == [{'area': 3, 'box': [0, 0, 1, 1]}, {'area': 2, 'box': [3, 0, 3, 1]}]
assert len(regions([[1, 0, 1]], 2)) == 0
print('Region tests passed')
