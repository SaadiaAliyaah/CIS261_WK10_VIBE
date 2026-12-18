#Saadia Hopkins
#CIS261
#Vibe Coding

import math
import os
import sys

DATA_FILE = "student_grades.txt"


def calculate_average(test1, test2, test3):
    return (test1 + test2 + test3) / 3


def calculate_grade(average):
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


def load_students(filename=DATA_FILE):
    students = []
    try:
        with open(filename, "r", encoding="utf-8") as file:
            lines = file.readlines()
    except FileNotFoundError:
        return students
    except (OSError, UnicodeError) as error:
        print(f"Error loading student records: {error}")
        return students

    for line_number, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        try:
            fields = line.rstrip("\r\n").split("|")
            if len(fields) != 7:
                raise ValueError("expected seven pipe-delimited fields")

            name, student_id = fields[0].strip(), fields[1].strip()
            test1, test2, test3 = (float(value) for value in fields[2:5])
            saved_average = float(fields[5])
            saved_grade = fields[6].strip()
            scores = (test1, test2, test3)

            if not name or not student_id:
                raise ValueError("student name and ID cannot be blank")
            if any(not math.isfinite(score) or not 0 <= score <= 100 for score in scores):
                raise ValueError("test scores must be between 0 and 100")

            average = calculate_average(*scores)
            grade = calculate_grade(average)
            if not math.isfinite(saved_average) or not 0 <= saved_average <= 100:
                raise ValueError("average must be between 0 and 100")
            if f"{saved_average:.2f}" != f"{average:.2f}" or saved_grade != grade:
                raise ValueError("saved average or grade does not match test scores")
            if any(student["id"] == student_id for student in students):
                raise ValueError(f"duplicate student ID {student_id!r}")

            students.append(
                {
                    "name": name,
                    "id": student_id,
                    "test1": test1,
                    "test2": test2,
                    "test3": test3,
                    "average": average,
                    "grade": grade,
                }
            )
        except ValueError as error:
            print(f"Skipping invalid record on line {line_number}: {error}.")
    return students


def save_students(students, filename=DATA_FILE):
    try:
        with open(filename, "w", encoding="utf-8") as file:
            for student in students:
                file.write(
                    f"{student['name']}|{student['id']}|"
                    f"{student['test1']:.2f}|{student['test2']:.2f}|"
                    f"{student['test3']:.2f}|{student['average']:.2f}|"
                    f"{student['grade']}\n"
                )
    except (OSError, UnicodeError) as error:
        print(f"Error saving student records: {error}")
        return False

    print(f"Saved {len(students)} student record(s) to {filename}.")
    return True


def get_text_value(prompt, field_name):
    while True:
        value = input(prompt).strip()
        if not value:
            print(f"{field_name} cannot be blank.")
        elif "|" in value:
            print(f"{field_name} cannot contain the | character.")
        else:
            return value


def get_test_score(test_number):
    while True:
        try:
            score = float(input(f"Test {test_number} score (0-100): "))
        except ValueError:
            print("Enter a number between 0 and 100.")
            continue
        if not math.isfinite(score) or not 0 <= score <= 100:
            print("Score must be between 0 and 100.")
            continue
        return score


def add_student(students):
    name = get_text_value("Student name: ", "Student name")
    student_id = get_text_value("Student ID: ", "Student ID")
    if any(student["id"] == student_id for student in students):
        print("That student ID already exists.")
        return

    test1 = get_test_score(1)
    test2 = get_test_score(2)
    test3 = get_test_score(3)
    average = calculate_average(test1, test2, test3)
    grade = calculate_grade(average)
    students.append(
        {
            "name": name,
            "id": student_id,
            "test1": test1,
            "test2": test2,
            "test3": test3,
            "average": average,
            "grade": grade,
        }
    )
    print(f"Added {name}. Average: {average:.2f}, Grade: {grade}.")


def print_table_header():
    print(
        f"{'Student Name':<24} {'Student ID':<14} "
        f"{'Test 1':>8} {'Test 2':>8} {'Test 3':>8} "
        f"{'Average':>9} {'Grade':>5}"
    )
    print("-" * 84)


def print_student_row(student):
    print(
        f"{student['name']:<24.24} {student['id']:<14.14} "
        f"{student['test1']:>8.2f} {student['test2']:>8.2f} "
        f"{student['test3']:>8.2f} {student['average']:>9.2f} "
        f"{student['grade']:>5}"
    )


def display_students(students):
    if not students:
        print("No student records to display.")
        return
    print("\nStudent Grades")
    print_table_header()
    for student in students:
        print_student_row(student)


def search_student_by_name(students):
    search_name = input("Enter the student's name to search for: ").strip()
    matches = [
        student for student in students
        if student["name"].casefold() == search_name.casefold()
    ]
    if not matches:
        print("No student found with that name.")
        return
    print("\nSearch Results")
    print_table_header()
    for student in matches:
        print_student_row(student)


def display_class_statistics(students):
    if not students:
        print("No student records available for statistics.")
        return
    highest = max(students, key=lambda student: student["average"])
    lowest = min(students, key=lambda student: student["average"])
    class_average = sum(student["average"] for student in students) / len(students)
    print(f"Highest average: {highest['name']} ({highest['average']:.2f})")
    print(f"Lowest average: {lowest['name']} ({lowest['average']:.2f})")
    print(f"Class average: {class_average:.2f}")


def get_menu_choice():
    prompt = "Choose an option (1-5, or press ESC to save and exit): "
    if not sys.stdin.isatty():
        return input(prompt).strip()

    characters = []
    if os.name == "nt":
        import msvcrt

        print(prompt, end="", flush=True)
        while True:
            character = msvcrt.getwch()
            if character == "\x1b":
                print()
                return "\x1b"
            if character in ("\r", "\n"):
                print()
                return "".join(characters).strip()
            if character == "\b":
                if characters:
                    characters.pop()
                    print("\b \b", end="", flush=True)
            else:
                characters.append(character)
                print(character, end="", flush=True)

    import termios
    import tty

    file_descriptor = sys.stdin.fileno()
    previous_settings = termios.tcgetattr(file_descriptor)
    choice = None
    try:
        tty.setcbreak(file_descriptor)
        print(prompt, end="", flush=True)
        while True:
            character = sys.stdin.read(1)
            if character == "\x1b":
                choice = "\x1b"
                break
            if character in ("\r", "\n"):
                break
            characters.append(character)
    finally:
        termios.tcsetattr(file_descriptor, termios.TCSADRAIN, previous_settings)

    print()
    if choice is not None:
        return choice
    return "".join(characters).strip()


def main():
    students = load_students()
    print(f"Loaded {len(students)} student record(s).")
    while True:
        print(
            "\nStudent Grade Calculator\n"
            "1. Add a New Student\n"
            "2. Display All Students\n"
            "3. Search for a Student by Name\n"
            "4. Display Class Statistics\n"
            "5. Save and Exit"
        )
        choice = get_menu_choice()
        if choice == "1":
            add_student(students)
        elif choice == "2":
            display_students(students)
        elif choice == "3":
            search_student_by_name(students)
        elif choice == "4":
            display_class_statistics(students)
        elif choice == "5" or choice == "\x1b" or choice.casefold() == "esc":
            if save_students(students):
                print("Goodbye.")
                break
            print("Records were not saved. Choose option 5 to try again.")
        else:
            print("Invalid choice. Choose an option from 1 to 5.")


if __name__ == "__main__":
    main()
