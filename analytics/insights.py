
import pandas as pd


# --------------------------------------------------
# 1. HELPER FUNCTIONS
# --------------------------------------------------

def calculate_percentage(part, total):

    if total == 0:
        return 0

    return (part / total) * 100


def find_column_by_keywords(columns, keywords):
    """
    Identify a relevant column using exact matches first,
    followed by keyword matches.
    """

    normalized = {
        str(column).lower().replace(" ", "_"): column
        for column in columns
    }

    for keyword in keywords:
        if keyword in normalized:
            return normalized[keyword]

    for column in columns:

        column_name = str(column).lower()

        for keyword in keywords:

            if keyword in column_name:
                return column

    return None


def add_insight(
    insights,
    insight_type,
    priority,
    description,
    recommendation,
    affected_count=None,
    affected_unit=None,
    affected_percentage=None,
    metric_column=None,
    metric_value=None,
    business_category=None
):
    insights.append({
        "Type": insight_type,
        "Priority": priority,
        "Insight": description,
        "Recommendation": recommendation,
        "Affected Count": affected_count,
        "Affected Unit": affected_unit,
        "Affected Percentage": affected_percentage,
        "Metric Column": metric_column,
        "Metric Value": metric_value,
        "Business Category": business_category
    })



# --------------------------------------------------
# 2. BUSINESS INSIGHT GENERATOR
# --------------------------------------------------

def generate_business_insights(df):

    insights = []

    if df is None or df.empty:
        return pd.DataFrame()

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    categorical_columns = df.select_dtypes(
        include=["object", "category", "bool", "string"]
    ).columns.tolist()

    datetime_columns = df.select_dtypes(
        include=["datetime", "datetimetz"]
    ).columns.tolist()

    # --------------------------------------------------
    # 3. DATA QUALITY ANALYSIS
    # --------------------------------------------------

    missing_values = int(
        df.isnull().sum().sum()
    )

    total_cells = df.shape[0] * df.shape[1]

    missing_percentage = calculate_percentage(
        missing_values,
        total_cells
    )

    if missing_percentage > 20:

        add_insight(
            insights,
            "Data Quality",
            "High",
            f"{missing_percentage:.1f}% of dataset values are missing.",
            "Investigate missing data in important business columns "
            "before using the dataset for decisions.",
            affected_count=missing_values,
            affected_unit="cells",
            affected_percentage=missing_percentage,
            metric_value=missing_percentage,
            business_category="Data Quality"
        )

    elif missing_percentage > 5:

        add_insight(
            insights,
            "Data Quality",
            "Medium",
            f"{missing_percentage:.1f}% of dataset values are missing.",
            "Review columns with missing values and apply "
            "appropriate cleaning strategies.",
            affected_count=missing_values,
            affected_unit="cells",
            affected_percentage=missing_percentage,
            metric_value=missing_percentage,
            business_category="Data Quality"
        )

    duplicate_count = int(df.duplicated().sum())

    if duplicate_count > 0:

        duplicate_percentage = calculate_percentage(
            duplicate_count,
            len(df)
        )

        add_insight(
            insights,
            "Data Quality",
            "High" if duplicate_percentage > 5 else "Medium",
            f"{duplicate_count} duplicate rows were detected "
            f"({duplicate_percentage:.1f}% of records).",
            "Validate duplicate records and remove only those "
            "that represent unintended repetitions.",
            affected_count=duplicate_count,
            affected_unit="rows",
            affected_percentage=duplicate_percentage,
            metric_value=duplicate_percentage,
            business_category="Data Quality"
        )

    # --------------------------------------------------
    # 4. IDENTIFY BUSINESS METRIC COLUMNS
    # --------------------------------------------------

    revenue_column = find_column_by_keywords(
        numeric_columns,
        ["revenue", "sales", "turnover"]
    )

    profit_column = find_column_by_keywords(
        numeric_columns,
        ["profit", "net_income"]
    )

    quantity_column = find_column_by_keywords(
        numeric_columns,
        ["quantity", "qty", "units_sold"]
    )

    # Avoid treating identifiers as business metrics.
    identifier_keywords = [
        "id", "code", "zip", "postal", "phone"
    ]

    analysis_numeric_columns = [
        column for column in numeric_columns
        if not any(
            keyword in column.lower().split("_")
            for keyword in identifier_keywords
        )
    ]

    # --------------------------------------------------
    # 5. OUTLIER DETECTION
    # --------------------------------------------------

    for column in analysis_numeric_columns:

        series = pd.to_numeric(
            df[column],
            errors="coerce"
        ).dropna()

        if len(series) < 5:
            continue

        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)

        iqr = q3 - q1

        if iqr == 0:
            continue

        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr

        outliers = series[
            (series < lower_bound)
            | (series > upper_bound)
        ]

        if len(outliers) > 0:

            percentage = calculate_percentage(
                len(outliers),
                len(series)
            )

            add_insight(
                insights,
                "Anomaly",
                "Medium",
                f"{column} contains {len(outliers)} potential "
                f"outliers ({percentage:.1f}% of valid values).",
                f"Investigate unusual {column} observations "
                "before deciding whether they are genuine "
                "business events or data errors.",
                affected_count=len(outliers),
                affected_unit="values",
                affected_percentage=percentage,
                metric_column=column,
                business_category="Anomaly"
            )

    # --------------------------------------------------
    # 6. DISTRIBUTION ANALYSIS
    # --------------------------------------------------

    for column in analysis_numeric_columns:

        series = pd.to_numeric(
            df[column],
            errors="coerce"
        ).dropna()

        if len(series) < 10:
            continue

        mean_value = series.mean()
        median_value = series.median()

        if median_value == 0:
            continue

        difference = calculate_percentage(
            abs(mean_value - median_value),
            abs(median_value)
        )

        if difference > 30:

            direction = (
                "higher" if mean_value > median_value
                else "lower"
            )

            add_insight(
                insights,
                "Distribution",
                "Medium",
                f"{column} has a mean of {mean_value:,.2f} "
                f"and a median of {median_value:,.2f}, "
                "indicating a potentially skewed distribution.",
                f"Use median and distribution-based measures "
                f"when evaluating {column}. Investigate "
                f"observations influencing the {direction} mean."
            )

    # --------------------------------------------------
    # 7. FINANCIAL PERFORMANCE
    # --------------------------------------------------

    if revenue_column:

        revenue = pd.to_numeric(
            df[revenue_column],
            errors="coerce"
        ).dropna()

        if not revenue.empty:

            total_revenue = revenue.sum()
            average_revenue = revenue.mean()

            add_insight(
                insights,
                "Financial Summary",
                "Low",
                f"Total {revenue_column} is "
                f"{total_revenue:,.2f}, with an average of "
                f"{average_revenue:,.2f} per record.",
                f"Evaluate {revenue_column} across available "
                "business segments and time periods to "
                "understand performance drivers."
            )

    # --------------------------------------------------
    # 8. PROFITABILITY ANALYSIS
    # --------------------------------------------------

    if profit_column:

        profit = pd.to_numeric(
            df[profit_column],
            errors="coerce"
        ).dropna()

        if not profit.empty:

            negative_count = int(
                (profit < 0).sum()
            )

            if negative_count > 0:

                percentage = calculate_percentage(
                    negative_count,
                    len(profit)
                )

                add_insight(
                    insights,
                    "Profitability",
                    "High" if percentage >= 10 else "Medium",
                    f"{negative_count} records have negative "
                    f"{profit_column} values "
                    f"({percentage:.1f}% of valid records).",
                    f"Investigate negative {profit_column} "
                    "transactions and identify the associated "
                    "products, regions, or customers."
                )

    # --------------------------------------------------
    # 9. BUSINESS SEGMENT PERFORMANCE
    # --------------------------------------------------

    if revenue_column:

        for category_column in categorical_columns:

            valid_data = df[
                [category_column, revenue_column]
            ].copy()

            valid_data[revenue_column] = pd.to_numeric(
                valid_data[revenue_column],
                errors="coerce"
            )

            valid_data = valid_data.dropna()

            if len(valid_data) < 5:
                continue

            grouped = (
                valid_data.groupby(category_column)[revenue_column]
                .sum()
                .sort_values(ascending=False)
            )

            if len(grouped) < 2:
                continue

            total = grouped.sum()

            if total <= 0:
                continue

            top_category = grouped.index[0]
            top_sales = grouped.iloc[0]

            share = calculate_percentage(
                top_sales,
                total
            )

            if share >= 60:

                add_insight(
                    insights,
                    "Revenue Concentration",
                    "Medium",
                    f"'{top_category}' in {category_column} "
                    f"contributes {share:.1f}% of total "
                    f"{revenue_column}.",
                    f"Investigate revenue dependence on "
                    f"'{top_category}' and evaluate growth "
                    f"opportunities in other {category_column} "
                    "segments."
                )

            add_insight(
                insights,
                "Segment Performance",
                "Low",
                f"'{top_category}' is the highest-revenue "
                f"segment in {category_column}, generating "
                f"{top_sales:,.2f} in {revenue_column}.",
                f"Compare revenue and profitability across "
                f"{category_column} segments to understand "
                "the drivers of performance."
            )

    # --------------------------------------------------
    # 10. PROFIT BY BUSINESS SEGMENT
    # --------------------------------------------------

    if profit_column:

        for category_column in categorical_columns:

            valid_data = df[
                [category_column, profit_column]
            ].copy()

            valid_data[profit_column] = pd.to_numeric(
                valid_data[profit_column],
                errors="coerce"
            )

            valid_data = valid_data.dropna()

            if len(valid_data) < 5:
                continue

            grouped_profit = (
                valid_data.groupby(category_column)[profit_column]
                .sum()
                .sort_values()
            )

            if len(grouped_profit) < 2:
                continue

            lowest_category = grouped_profit.index[0]
            lowest_profit = grouped_profit.iloc[0]

            if lowest_profit < 0:

                add_insight(
                    insights,
                    "Segment Profitability",
                    "High",
                    f"'{lowest_category}' in {category_column} "
                    f"has a combined negative {profit_column} "
                    f"of {lowest_profit:,.2f}.",
                    f"Investigate costs, pricing, and transactions "
                    f"associated with '{lowest_category}'."
                )

    # --------------------------------------------------
    # 11. TIME-BASED PERFORMANCE ANALYSIS
    # --------------------------------------------------

    if revenue_column and datetime_columns:

        date_column = datetime_columns[0]

        time_data = df[
            [date_column, revenue_column]
        ].copy()

        time_data[revenue_column] = pd.to_numeric(
            time_data[revenue_column],
            errors="coerce"
        )

        time_data = time_data.dropna()

        if len(time_data) >= 5:

            time_data["Period"] = (
                time_data[date_column]
                .dt.to_period("M")
            )

            monthly_sales = (
                time_data.groupby("Period")[revenue_column]
                .sum()
                .sort_index()
            )

            if len(monthly_sales) >= 2:

                highest_period = monthly_sales.idxmax()
                lowest_period = monthly_sales.idxmin()

                highest_value = monthly_sales.max()
                lowest_value = monthly_sales.min()

                add_insight(
                    insights,
                    "Time Trend",
                    "Medium",
                    f"Highest monthly {revenue_column} occurred "
                    f"in {highest_period}, reaching "
                    f"{highest_value:,.2f}. The lowest was "
                    f"{lowest_value:,.2f} in {lowest_period}.",
                    "Investigate transactions contributing to "
                    "the highest and lowest monthly values. "
                    "Compare periods before drawing conclusions "
                    "about growth or decline."
                )

    # --------------------------------------------------
    # 12. RETURN RESULTS
    # --------------------------------------------------

    return pd.DataFrame(insights)
