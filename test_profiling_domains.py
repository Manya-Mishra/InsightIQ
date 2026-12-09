
import pandas as pd

from analytics.profiling import profile_dataset


# --------------------------------------------------
# 1. SALES / E-COMMERCE DATASET
# --------------------------------------------------

sales_data = {
    "Order_ID": [1001, 1002, 1003, 1004],
    "Product": ["Laptop", "Phone", "Tablet", "Laptop"],
    "Category": ["Electronics", "Electronics", "Electronics", "Electronics"],
    "Quantity": [2, 1, 3, 2],
    "Revenue": [100000, 30000, 45000, 100000],
    "Order_Date": [
        "2026-01-10",
        "2026-01-12",
        "2026-01-15",
        "2026-01-18"
    ]
}


# --------------------------------------------------
# 2. HR / EMPLOYEE DATASET
# --------------------------------------------------

hr_data = {
    "Employee_ID": [101, 102, 103, 104],
    "Employee_Name": ["Aman", "Riya", "Karan", "Neha"],
    "Department": ["IT", "HR", "Finance", "IT"],
    "Age": [25, 28, 32, 26],
    "Experience": [2, 5, 8, 3],
    "Performance_Score": [4.2, 3.8, 4.5, 4.0],
    "Joining_Date": [
        "2022-01-10",
        "2021-05-12",
        "2019-08-20",
        "2023-02-15"
    ]
}


# --------------------------------------------------
# 3. EDUCATION / STUDENT DATASET
# --------------------------------------------------

education_data = {
    "Student_ID": [1, 2, 3, 4],
    "Student_Name": ["Asha", "Rahul", "Priya", "Arjun"],
    "Course": ["MCA", "BCA", "MCA", "BBA"],
    "Attendance": [85, 72, 95, 68],
    "Marks": [88, 75, 92, 65],
    "Result": ["Pass", "Pass", "Pass", "Pass"]
}


# --------------------------------------------------
# TEST EACH DATASET
# --------------------------------------------------

datasets = {
    "SALES DATASET": pd.DataFrame(sales_data),
    "HR DATASET": pd.DataFrame(hr_data),
    "EDUCATION DATASET": pd.DataFrame(education_data)
}


for dataset_name, dataset in datasets.items():

    print("\n" + "=" * 50)
    print(dataset_name)
    print("=" * 50)

    result = profile_dataset(dataset)

    print("\nDATASET SUMMARY")
    print(result["dataset_summary"])

    print("\nCOLUMN ROLES")

    for index, row in result["column_profiles"].iterrows():
        print(
            f"{row['Column']}: "
            f"{row['Detected Role']}"
        )


# --------------------------------------------------
# 3. Numeric identifier test (NEW)
# --------------------------------------------------

print("\n" + "=" * 50)
print("NUMERIC IDENTIFIER TEST")
print("=" * 50)

identifier_data = pd.DataFrame({
    "Customer_Code": [10001, 10002, 10003, 10004],
    "Customer_Age": [22, 25, 31, 28],
    "Phone_Number": [9876543210, 9876543211, 9876543212, 9876543213],
    "Purchase_Amount": [500, 700, 300, 900]
})

result = profile_dataset(identifier_data)

for index, row in result["column_profiles"].iterrows():
    print(f"{row['Column']}: {row['Detected Role']}")