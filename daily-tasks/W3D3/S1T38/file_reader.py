from pathlib import Path
def read_file(filename):
    file_path = Path(__file__).parent / filename

    with open(file_path, "r", encoding="utf-8") as file:
        for line in file:
            yield line.strip()
# Main program
print("Reading File Line by Line:")

for line in read_file("sample.txt"):
    print(line)
