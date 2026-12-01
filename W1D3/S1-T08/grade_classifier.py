
def get_grade(marks):

    if marks < 0 or marks > 100:
        return "Invalid marks! Enter marks between 0 and 100."

    elif marks >= 90:
        return "A Grade"

    elif marks >= 80:
        return "B Grade"

    elif marks >= 70:
        return "C Grade"

    elif marks >= 60:
        return "D Grade"

    elif marks >= 50:
        return "E Grade"

    else:
        return "Fail"


def main():
    print("Welcome to Grade Classifier!")

    marks = int(input("Enter your marks: "))

    grade = get_grade(marks)

    print("Your Result:", grade)

if __name__ == "__main__":
    main()