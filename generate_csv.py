import csv
import random

first_names = [
    "Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Sai", "Reyansh", "Ayaan",
    "Krishna", "Ishaan", "Rohan", "Rahul", "Raju", "Rishav", "Ankit", "Siddharth",
    "Ananya", "Diya", "Saanvi", "Aadhya", "Kavya", "Priya", "Sneha", "Neha",
    "Pooja", "Riya", "Shreya", "Meera", "Tanvi", "Ishita", "Nandini", "Aditi"
]

last_names = [
    "Thakur", "Kumar", "Ranjan", "Sharma", "Verma", "Gupta", "Das", "Bose",
    "Chatterjee", "Banerjee", "Mukherjee", "Roy", "Sen", "Singh", "Patel",
    "Yadav", "Mishra", "Pandey", "Choudhary", "Ghosh", "Saha", "Mondal"
]

departments = ["IT", "CSE", "ECE", "EE", "ME", "CE"]

# Keep the seed fixed so you get consistent test data if you re-run it
random.seed(42)

output_file = "students.csv"
num_rows = 1000

with open(output_file, mode="w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    # Header row (matches the exact columns used by load_csv.py)
    writer.writerow(["id", "name", "department", "marks"])

    for student_id in range(1, num_rows + 1):
        name = f"{random.choice(first_names)} {random.choice(last_names)}"
        department = random.choice(departments)
        marks = random.randint(40, 100)
        writer.writerow([student_id, name, department, marks])

print(f"Successfully generated {output_file} with {num_rows} student records!")