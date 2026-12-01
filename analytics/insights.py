import pandas as pd


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def find_column_by_keywords(columns, keywords):
    """
    Find the first column whose name contains
    one of the given keywords.
    """

    for column in columns:

        column_lower = column.lower()

        for keyword in keywords:

            if keyword in column_lower:
                return column

    return None


def calculate_percentage(part, total):
    """
    Safely calculate percentage.
    """

    if total == 0:
        return 0

    return (part / total) * 100


# --------------------------------------------------
# BUSINESS INSIGHT GENERATOR
# --------------------------------------------------

def generate_business_insights(df):

    insights = []

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    categorical_columns = df.select_dtypes(
        include=[
            "object",
            "category",
            "bool",
            "string"
        ]
    ).columns.tolist()

    # --------------------------------------------------
    # 1. DATA QUALITY INSIGHT
    # --------------------------------------------------

    missing_values = int(
        df.isnull().sum().sum()
    )

    total_cells = df.shape[0] * df.shape[1]

    if total_cells > 0:

        missing_percentage = (
            missing_values / total_cells
        ) * 100

    else:
        missing_percentage = 0

    if missing_percentage > 20:

        insights.append({
            "Type": "Data Quality",
            "Priority": "High",
            "Insight": (
                f"{missing_percentage:.1f}% of all dataset values "
                "are missing."
            ),
            "Recommendation": (
                "Investigate the source of missing data and "
                "apply appropriate imputation or collection "
                "strategies before using the dataset for "
                "business decisions."
            )
        })

    elif missing_percentage > 5:

        insights.append({
            "Type": "Data Quality",
            "Priority": "Medium",
            "Insight": (
                f"{missing_percentage:.1f}% of dataset values "
                "are missing."
            ),
            "Recommendation": (
                "Review columns with high missing-value rates "
                "and apply suitable cleaning or data-collection "
                "improvements."
            )
        })

    else:

        insights.append({
            "Type": "Data Quality",
            "Priority": "Low",
            "Insight": (
                f"Only {missing_percentage:.1f}% of dataset values "
                "are missing."
            ),
            "Recommendation": (
                "Data completeness is relatively good, but "
                "important business columns should still be "
                "checked individually."
            )
        })

    # --------------------------------------------------
    # 2. DUPLICATE DATA INSIGHT
    # --------------------------------------------------

    duplicate_count = int(
        df.duplicated().sum()
    )

    if duplicate_count > 0:

        duplicate_percentage = calculate_percentage(
            duplicate_count,
            len(df)
        )

        insights.append({
            "Type": "Data Quality",
            "Priority": (
                "High"
                if duplicate_percentage > 5
                else "Medium"
            ),
            "Insight": (
                f"{duplicate_count:,} duplicate rows were "
                f"detected ({duplicate_percentage:.1f}% of records)."
            ),
            "Recommendation": (
                "Validate duplicate records and remove them "
                "when they represent repeated transactions "
                "rather than legitimate business events."
            )
        })

    # --------------------------------------------------
    # 3. OUTLIER INSIGHT
    # --------------------------------------------------

    for column in numeric_columns:

        series = df[column].dropna()

        if len(series) < 5:
            continue

        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)

        iqr = q3 - q1

        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr

        outliers = series[
            (series < lower_bound)
            | (series > upper_bound)
        ]

        if len(outliers) > 0:

            outlier_percentage = (
                len(outliers) / len(series)
            ) * 100

            if outlier_percentage >= 5:

                insights.append({
                    "Type": "Anomaly",
                    "Priority": "Medium",
                    "Insight": (
                        f"{column} contains "
                        f"{len(outliers):,} potential outliers "
                        f"({outlier_percentage:.1f}% of valid values)."
                    ),
                    "Recommendation": (
                        f"Investigate unusual {column} values "
                        "to determine whether they represent "
                        "genuine business events, data-entry errors, "
                        "or exceptional transactions."
                    )
                })

    # --------------------------------------------------
    # 4. NUMERIC DISTRIBUTION INSIGHT
    # --------------------------------------------------

    for column in numeric_columns:

        series = df[column].dropna()

        if len(series) < 10:
            continue

        mean_value = series.mean()
        median_value = series.median()

        if median_value != 0:

            difference_percentage = (
                abs(mean_value - median_value)
                / abs(median_value)
            ) * 100

            if difference_percentage > 20:

                direction = (
                    "higher"
                    if mean_value > median_value
                    else "lower"
                )

                insights.append({
                    "Type": "Distribution",
                    "Priority": "Medium",
                    "Insight": (
                        f"{column} has a mean of "
                        f"{mean_value:,.2f} compared with a median "
                        f"of {median_value:,.2f}, indicating a "
                        f"potentially skewed distribution."
                    ),
                    "Recommendation": (
                        f"Use the median alongside the mean when "
                        f"evaluating {column}, and investigate "
                        f"whether extreme values are driving the "
                        f"average {direction}."
                    )
                })

    # --------------------------------------------------
    # 5. CATEGORY CONCENTRATION
    # --------------------------------------------------

    for column in categorical_columns:

        unique_count = df[column].nunique(
            dropna=True
        )

        if unique_count < 2:
            continue

        value_counts = (
            df[column]
            .value_counts(normalize=True)
        )

        top_category = value_counts.index[0]
        top_percentage = value_counts.iloc[0] * 100

        if top_percentage >= 60:

            insights.append({
                "Type": "Customer/Product Concentration",
                "Priority": "Medium",
                "Insight": (
                    f"{top_percentage:.1f}% of records belong "
                    f"to '{top_category}' in the {column} category."
                ),
                "Recommendation": (
                    f"Review dependence on '{top_category}' "
                    f"and evaluate opportunities to diversify "
                    f"the {column} mix."
                )
            })

    # --------------------------------------------------
    # 6. SALES / REVENUE INSIGHT
    # --------------------------------------------------

    revenue_column = find_column_by_keywords(
        numeric_columns,
        [
            "revenue",
            "sales",
            "amount",
            "turnover"
        ]
    )

    if revenue_column:

        revenue = df[revenue_column].dropna()

        if not revenue.empty:

            total_revenue = revenue.sum()

            average_revenue = revenue.mean()

            insights.append({
                "Type": "Financial Performance",
                "Priority": "High",
                "Insight": (
                    f"Total {revenue_column} is "
                    f"{total_revenue:,.2f}, with an average "
                    f"value of {average_revenue:,.2f} per record."
                ),
                "Recommendation": (
                    f"Use {revenue_column} as a primary performance "
                    "metric and segment it by important categorical "
                    "dimensions to identify the strongest and weakest "
                    "business areas."
                )
            })

    # --------------------------------------------------
    # 7. PROFIT INSIGHT
    # --------------------------------------------------

    profit_column = find_column_by_keywords(
        numeric_columns,
        [
            "profit",
            "net_income",
            "margin"
        ]
    )

    if profit_column:

        profit = df[profit_column].dropna()

        if not profit.empty:

            negative_profit_count = (
                profit < 0
            ).sum()

            negative_profit_percentage = calculate_percentage(
                negative_profit_count,
                len(profit)
            )

            if negative_profit_count > 0:

                insights.append({
                    "Type": "Profitability",
                    "Priority": "High",
                    "Insight": (
                        f"{negative_profit_count:,} records have "
                        f"negative {profit_column} values "
                        f"({negative_profit_percentage:.1f}% of valid records)."
                    ),
                    "Recommendation": (
                        f"Investigate the segments, products, "
                        f"customers, or transactions associated "
                        f"with negative {profit_column} values."
                    )
                })

    # --------------------------------------------------
    # 8. QUANTITY INSIGHT
    # --------------------------------------------------

    quantity_column = find_column_by_keywords(
        numeric_columns,
        [
            "quantity",
            "units",
            "qty"
        ]
    )

    if quantity_column:

        quantity = df[quantity_column].dropna()

        if not quantity.empty:

            average_quantity = quantity.mean()

            insights.append({
                "Type": "Volume",
                "Priority": "Medium",
                "Insight": (
                    f"Average {quantity_column} per record is "
                    f"{average_quantity:,.2f}."
                ),
                "Recommendation": (
                    f"Analyze {quantity_column} across products, "
                    "customers, regions, or other available "
                    "business dimensions to identify volume drivers."
                )
            })

    return pd.DataFrame(insights)