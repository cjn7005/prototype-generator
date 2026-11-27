import sqlglot

with open("input/sql/INIT.sql") as file:
    trees = sqlglot.parse(file.read())
    
    for tree in trees:
        print(list(tree.walk(True, lambda exp: print(type(exp), exp, end="\n\n"))))