
import pandas as pd

from analytics.profiling import profile_dataset


# Create a sample dataset
data = {
    "Customer_ID": [101, 102, 103, 104, 104],
    "Age": [22, 25, None, 28, 28],
    "Department": ["IT", "HR", "IT", None, None],
    "Joining_Date": [
        "2024-01-10",
        "2023-05-12",
        "2022-08-20",
        None,
        None
    ],
    "Salary": [25000, 30000, 45000, 35000, 35000],
    "Is_Active": [True, False, True, True, True],
    "Notes": ["Good", "Average", "Excellent", "Good", "Good"]
}

df = pd.DataFrame(data)

# Generate the profile
result = profile_dataset(df)

print("\nDATASET SUMMARY")
print(result["dataset_summary"])


print("\nCOLUMN PROFILES")

for index, row in result["column_profiles"].iterrows():

    print(f"\nColumn: {row['Column']}")
    print(f"Detected Role: {row['Detected Role']}")
    print(f"Missing Values: {row['Missing Values']}")
    print(f"Missing Percentage: {row['Missing Percentage']}%")
    print(f"Unique Values: {row['Unique Values']}")
    print(f"Unique Percentage: {row['Unique Percentage']}%")

    if row["Detected Role"] == "numeric_measure":
        print(f"Minimum: {row['Minimum']}")
        print(f"Maximum: {row['Maximum']}")
        print(f"Mean: {row['Mean']}")
        print(f"Median: {row['Median']}")

    if row["Detected Role"] == "date":
        print(f"Earliest Date: {row['Earliest Date']}")
        print(f"Latest Date: {row['Latest Date']}")

    print(f"Sample Values: {row['Sample Values']}")


