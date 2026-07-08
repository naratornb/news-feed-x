from feed import relevant

assert relevant('CFCPys', 'Enzo trains alone today')            # dedicated: no filter
assert relevant('FabrizioRomano', 'Chelsea have agreed terms')  # keyword, no tag
assert relevant('Matt_Law_DT', 'Big news #CFC')                 # tag, case-insensitive
assert not relevant('TheAthletic', 'Arsenal sign a keeper')     # general, irrelevant
print('ok')
