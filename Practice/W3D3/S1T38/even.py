def eve(n):
    for x in range(n):
        if x % 2 == 0:
            yield x

for i in eve(10):
    print(i)