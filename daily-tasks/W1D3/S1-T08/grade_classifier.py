def classify_grade(score: float) -> str:
    if score < 0 or score > 100:
        raise ValueError("Score must be between 0 and 100.")
    if score >= 90:
        return "A"
    elif score >= 80:
        return "B"
    elif score >= 70:
        return "C"
    elif score >= 60:
        return "D"
    else:
        return "F"


def main() -> None:
    print("=== Grade Classifier ===")
    for marks in [95, 84, 72, 61, 45]:
        print(f"Score: {marks} -> Grade: {classify_grade(marks)}")


if __name__ == "__main__":
    main()
