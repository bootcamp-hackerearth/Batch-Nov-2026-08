
def read_file(filename):
    with open(filename, "r") as file:
        for line in file:
            yield line


with open("sample.txt", "w") as file:
    file.write("Hello\n")
    file.write("Welcome to Python\n")
    file.write("Learning Generators\n")


for line in read_file("sample.txt"):
    print(line, end="")
