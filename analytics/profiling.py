
import pandas as pd


# --------------------------------------------------
# 1. COLUMN ROLE DETECTION
# --------------------------------------------------

def detect_column_role(series, column_name):
    """
    Identify the likely role of a column using its
    data type, values, uniqueness, and column name.

    This is a heuristic classification, not a guarantee.
    """

    name = str(column_name).strip().lower()
    values = series.dropna()

    total_rows = len(series)
    non_null_count = len(values)

    if non_null_count == 0:
        return "empty"

    # A column with only one distinct non-null value
    if values.nunique() <= 1:
        return "constant"

    unique_count = values.nunique()
    unique_ratio = unique_count / non_null_count

    # Common identifier names
    id_keywords = [
        "id",
        "identifier",
        "code",
        "key",
        "customer_id",
        "employee_id",
        "order_id",
        "product_id",
        "transaction_id",
        "customer_code",
        "employee_code",
        "product_code",
        "order_code",
        "student_id",
        "student_code",
        "account_id",
        "account_number",
        "phone_number",
        "mobile_number",
        "postal_code",
        "zip_code"
    ]

    # Detect likely identifiers by name
    if (
        name in id_keywords
        or name.endswith("_id")
        or name.endswith("_code")
        or name.endswith("_key")
    ):
        return "identifier"

    # Detect date/time columns by name or values
    date_keywords = [
        "date", "time", "timestamp", "year",
        "month", "day"
    ]

    if any(keyword in name for keyword in date_keywords):
        parsed_dates = pd.to_datetime(
            values,
            errors="coerce",
            format="mixed")
        valid_ratio = parsed_dates.notna().mean()

        if valid_ratio >= 0.70:
            return "date"

    
    # Detect personal name columns
    name_keywords = [
        "name",
        "full_name",
        "first_name",
        "last_name",
        "employee_name",
        "student_name",
        "customer_name",
        "person_name"
    ]

    if name in name_keywords:
        return "text"

    
    # Detect boolean columns
    if pd.api.types.is_bool_dtype(series):
        return "boolean"

    if not pd.api.types.is_numeric_dtype(series):
        # Try date parsing when the column name is not obvious
        parsed_dates = pd.to_datetime(
            values,
            errors="coerce",
            format="mixed")
        valid_date_ratio = parsed_dates.notna().mean()

        if valid_date_ratio >= 0.85:
            return "date"

        # Detect text with many unique values
        if unique_ratio >= 0.80 and unique_count > 20:
            return "text"

        return "categorical"

    # Numeric columns: identify possible ID-like values
    if unique_ratio >= 0.95 and unique_count > 20:
        return "possible_identifier"

    # Remaining numeric columns are treated as measurements
    return "numeric_measure"


# --------------------------------------------------
# 2. PROFILE INDIVIDUAL COLUMNS
# --------------------------------------------------


def profile_columns(df):
    """
    Generate detailed statistics for every column.
    """

    column_profiles = []

    for column in df.columns:

        series = df[column]

        total_rows = len(series)
        non_null_count = int(series.notna().sum())
        missing_count = int(series.isna().sum())

        missing_percentage = (
            (missing_count / total_rows) * 100
            if total_rows > 0 else 0
        )

        unique_count = int(series.nunique(dropna=True))

        unique_percentage = (
            (unique_count / non_null_count) * 100
            if non_null_count > 0 else 0
        )

        role = detect_column_role(series, column)

        # Default values
        minimum = None
        maximum = None
        mean = None
        median = None
        earliest_date = None
        latest_date = None

        # Numeric statistics
        if role == "numeric_measure":

            numeric_values = pd.to_numeric(
                series,
                errors="coerce"
            ).dropna()

            if len(numeric_values) > 0:
                minimum = round(float(numeric_values.min()), 2)
                maximum = round(float(numeric_values.max()), 2)
                mean = round(float(numeric_values.mean()), 2)
                median = round(float(numeric_values.median()), 2)

        # Date statistics
        if role == "date":

            date_values = pd.to_datetime(
                series,
                errors="coerce",
                format="mixed"
            ).dropna()

            if len(date_values) > 0:
                earliest_date = str(date_values.min().date())
                latest_date = str(date_values.max().date())

        # Sample values
        sample_values = (
            series.dropna()
            .astype(str)
            .unique()[:5]
            .tolist()
        )

        column_profiles.append({
            "Column": column,
            "Data Type": str(series.dtype),
            "Detected Role": role,
            "Total Values": total_rows,
            "Non-Null Values": non_null_count,
            "Missing Values": missing_count,
            "Missing Percentage": round(missing_percentage, 2),
            "Unique Values": unique_count,
            "Unique Percentage": round(unique_percentage, 2),
            "Minimum": minimum,
            "Maximum": maximum,
            "Mean": mean,
            "Median": median,
            "Earliest Date": earliest_date,
            "Latest Date": latest_date,
            "Sample Values": sample_values
        })

    return pd.DataFrame(column_profiles)



# --------------------------------------------------
# 3. PROFILE THE COMPLETE DATASET
# --------------------------------------------------

def profile_dataset(df):
    """
    Generate an overall dataset profile and
    individual column profiles.
    """

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if df.empty:
        raise ValueError("The dataset contains no rows.")

    if len(df.columns) == 0:
        raise ValueError("The dataset contains no columns.")

    column_profiles = profile_columns(df)

    total_rows = len(df)
    total_columns = len(df.columns)

    total_cells = total_rows * total_columns

    missing_cells = int(df.isna().sum().sum())

    duplicate_rows = int(df.duplicated().sum())

    complete_rows = int(df.notna().all(axis=1).sum())

    incomplete_rows = total_rows - complete_rows

    data_completeness = (
        ((total_cells - missing_cells) / total_cells) * 100
        if total_cells > 0 else 0 )

    missing_percentage = (
        (missing_cells / total_cells) * 100
        if total_cells > 0 else 0
    )

    role_counts = (
        column_profiles["Detected Role"]
        .value_counts()
        .to_dict()
    )

    dataset_summary = {
        "Total Rows": total_rows,
        "Total Columns": total_columns,
        "Total Cells": total_cells,
        "Duplicate Rows": duplicate_rows,
        "Missing Cells": missing_cells,
        "Missing Percentage": round(missing_percentage, 2),
        "Complete Rows": complete_rows,
        "Incomplete Rows": incomplete_rows,
        "Data Completeness": round(data_completeness, 2),
        "Numeric Measures": role_counts.get("numeric_measure", 0),
        "Categorical Columns": role_counts.get("categorical", 0),
        "Date Columns": role_counts.get("date", 0),
        "Identifier Columns": role_counts.get("identifier", 0),
        "Possible Identifier Columns": role_counts.get(
            "possible_identifier", 0
        ),
        "Text Columns": role_counts.get("text", 0),
        "Boolean Columns": role_counts.get("boolean", 0),
        "Constant Columns": role_counts.get("constant", 0),
        "Empty Columns": role_counts.get("empty", 0)
    }

    return {
        "dataset_summary": dataset_summary,
        "column_profiles": column_profiles
    }
