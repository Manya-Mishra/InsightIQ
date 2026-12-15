
import hashlib
import io
import streamlit as st
import pandas as pd
import plotly.express as px

from pandas.errors import EmptyDataError

from analytics.cleaning import (
    get_data_quality_report,
    get_missing_value_report,
    clean_dataset,
)

from analytics.eda import (
    detect_outliers_iqr,
    calculate_correlation,
    analyze_categorical_column,
    get_distribution_summary,
    get_relationship_data,
    get_time_trend,
)

from analytics.recommendations import (
    generate_problem_statement,
    generate_business_impact,
    generate_recommendations,
)

from analytics.kpi import get_kpi_summary
from analytics.insights import generate_business_insights
from analytics.prioritization import rank_business_insights
from analytics.profiling import profile_dataset

# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Business Analyst",
    page_icon="📊",
    layout="wide"
)

st.title("📊 AI-Powered Business Analytics Platform")

st.write(
    "Upload your dataset to generate analytics, KPIs, "
    "statistical summaries, visualizations, and insights."
)


# --------------------------------------------------
# 2. FILE UPLOAD
# --------------------------------------------------

uploaded_file = st.file_uploader(
    "Upload your dataset",
    type=["csv", "xlsx"]
)

if uploaded_file is None:
    st.info("Please upload a CSV or Excel dataset to begin.")
    st.stop()


# --------------------------------------------------
# 3. LOAD AND VALIDATE DATASET
# --------------------------------------------------

file_bytes = uploaded_file.getvalue()

# Identify the actual uploaded file, not just its filename.
file_key = hashlib.sha256(file_bytes).hexdigest()

try:
    if uploaded_file.name.lower().endswith(".csv"):
        df = pd.read_csv(io.BytesIO(file_bytes))

    elif uploaded_file.name.lower().endswith(".xlsx"):
        df = pd.read_excel(
            io.BytesIO(file_bytes),
            engine="openpyxl"
        )

    else:
        st.error("Unsupported file format.")
        st.stop()

except EmptyDataError:
    st.error("The CSV file is empty.")
    st.stop()

except Exception as e:
    st.error(f"Unable to read the dataset: {e}")
    st.info(
        "Check that the file is valid, not corrupted, "
        "and in the selected format."
    )
    st.stop()


# --------------------------------------------------
# 4. DATASET VALIDATION
# --------------------------------------------------

if df.empty:
    st.error("The uploaded dataset contains no rows.")
    st.stop()

if len(df.columns) == 0:
    st.error("The dataset contains no columns.")
    st.stop()

# Standardize column names for analysis.
df.columns = df.columns.astype(str).str.strip()

# --------------------------------------------------
# 5. AUTOMATIC DATE COLUMN DETECTION
# --------------------------------------------------

date_keywords = ["date", "time", "timestamp"]

for column in df.select_dtypes(
    include=["object", "string"]
).columns:

    if any(
        keyword in column.lower()
        for keyword in date_keywords
    ):

        parsed_dates = pd.to_datetime(
            df[column],
            errors="coerce"
        )

        valid_ratio = parsed_dates.notna().mean()

        # Convert only when at least 70% of values
        # are successfully recognized as dates.
        if valid_ratio >= 0.70:
            df[column] = parsed_dates
            

if any(name == "" for name in df.columns):
    st.warning("Some columns have blank names.")

if df.columns.duplicated().any():
    st.warning(
        "Duplicate column names were detected. "
        "Rename them before proceeding with analysis."
    )
    st.dataframe(df.head(), use_container_width=True)
    st.stop()

# Generate dataset profile
try:
    profiling_results = profile_dataset(df)

except Exception as e:
    st.error(f"Unable to generate dataset profile: {e}")
    st.stop()

st.success("Dataset uploaded and loaded successfully!")


# --------------------------------------------------
# 6. DATASET PREVIEW
# --------------------------------------------------

st.header("1. Dataset Preview")

st.dataframe(
    df.head(10),
    use_container_width=True
)


# --------------------------------------------------
# 7. DATA QUALITY OVERVIEW
# --------------------------------------------------

st.header("2. Dataset Overview")

quality = get_data_quality_report(df)

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Rows", f"{quality['total_rows']:,}")

with col2:
    st.metric("Columns", f"{quality['total_columns']:,}")

with col3:
    st.metric(
        "Missing Values",
        f"{quality['total_missing_values']:,}"
    )

with col4:
    st.metric(
        "Duplicate Rows",
        f"{quality['duplicate_rows']:,}"
    )

# Additional profiling metrics

profile_summary = profiling_results["dataset_summary"]

st.subheader("Dataset Completeness")

profile_col1, profile_col2, profile_col3 = st.columns(3)

with profile_col1:
    st.metric(
        "Complete Rows",
        f"{profile_summary['Complete Rows']:,}"
    )

with profile_col2:
    st.metric(
        "Incomplete Rows",
        f"{profile_summary['Incomplete Rows']:,}"
    )

with profile_col3:
    st.metric(
        "Data Completeness",
        f"{profile_summary['Data Completeness']:.2f}%"
    )

# --------------------------------------------------
# 8. MISSING VALUE REPORT
# --------------------------------------------------

st.subheader("Missing Values by Column")

missing_report = get_missing_value_report(df)

st.dataframe(
    missing_report,
    use_container_width=True
)


# --------------------------------------------------
# 9. DETAILED COLUMN PROFILING
# --------------------------------------------------

st.header("3. Detailed Column Profiling")

st.write(
    "The platform automatically identifies column roles "
    "and calculates statistics based on the detected data type."
)

column_profiles = profiling_results["column_profiles"]

st.dataframe(
    column_profiles,
    use_container_width=True,
    hide_index=True
)


# ---------------------------------------------
# 10. COLUMN CLASSIFICATION
# ---------------------------------------------

st.header("4. Column Classification")

numeric_columns = df.select_dtypes(
    include="number"
).columns.tolist()

datetime_columns = df.select_dtypes(
    include=["datetime", "datetimetz"]
).columns.tolist()

categorical_columns = df.select_dtypes(
    include=["object", "category", "bool", "string"]
).columns.tolist()

col1, col2, col3 = st.columns(3)

with col1:
    st.write("**Numeric Columns**")
    st.write(numeric_columns or "None found")

with col2:
    st.write("**Categorical Columns**")
    st.write(categorical_columns or "None found")

with col3:
    st.write("**Datetime Columns**")
    st.write(datetime_columns or "None found")


# --------------------------------------------------
# 11. STATISTICAL SUMMARY
# --------------------------------------------------

st.header("5. Statistical Summary")

if numeric_columns:
    st.dataframe(
        df[numeric_columns].describe().T,
        use_container_width=True
    )
else:
    st.info("No numeric columns were found.")


# --------------------------------------------------
# 12. DATA VISUALIZATION
# --------------------------------------------------

st.header("6. Data Visualization")

if numeric_columns:

    chart_type = st.selectbox(
        "Choose a chart type",
        [
            "Histogram",
            "Box Plot",
            "Category-wise Bar Chart"
        ]
    )

    numeric_column = st.selectbox(
        "Select a numeric column",
        numeric_columns
    )

    if chart_type == "Histogram":

        fig = px.histogram(
            df,
            x=numeric_column,
            title=f"Distribution of {numeric_column}"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    elif chart_type == "Box Plot":

        fig = px.box(
            df,
            y=numeric_column,
            title=f"Box Plot of {numeric_column}"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    elif chart_type == "Category-wise Bar Chart":

        if categorical_columns:

            category_column = st.selectbox(
                "Select a categorical column",
                categorical_columns
            )

            chart_df = df[
                [category_column, numeric_column]
            ].copy()

            chart_df[category_column] = (
                chart_df[category_column]
                .astype("object")
                .fillna("(Missing)")
            )

            grouped_data = (
                chart_df.groupby(
                    category_column,
                    as_index=False,
                    observed=True
                )[numeric_column]
                .sum()
                .sort_values(
                    numeric_column,
                    ascending=False
                )
                .head(20)
            )

            if not grouped_data.empty:

                fig = px.bar(
                    grouped_data,
                    x=category_column,
                    y=numeric_column,
                    title=(
                        f"{numeric_column} by "
                        f"{category_column}"
                    )
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            else:
                st.info("No data is available for this chart.")

        else:
            st.info(
                "A category-wise bar chart requires "
                "at least one categorical column."
            )

else:
    st.info(
        "No numeric columns are available for "
        "numeric summaries or these charts."
    )


# --------------------------------------------------
# 13. DATA CLEANING CONTROLS
# --------------------------------------------------

st.divider()

st.header("7. Automated Data Cleaning")

st.write(
    "Select the operations you want to apply. "
    "Your original uploaded dataset will remain unchanged."
)

with st.expander("Configure Cleaning Options", expanded=True):

    remove_duplicates = st.checkbox(
        "Remove duplicate rows",
        value=True
    )

    trim_text = st.checkbox(
        "Remove leading and trailing spaces from text",
        value=True
    )

    fill_missing = st.checkbox(
        "Fill missing values",
        value=True
    )

    numeric_strategy = st.selectbox(
        "Numeric missing-value strategy",
        [
            "Median",
            "Mean",
            "Zero",
            "Leave unchanged"
        ]
    )

    categorical_strategy = st.selectbox(
        "Categorical missing-value strategy",
        [
            "Most frequent",
            "Unknown",
            "Leave unchanged"
        ]
    )

    st.caption(
        "Mean and median apply only to numeric columns. "
        "Choose strategies carefully because filling values "
        "can affect your analysis."
    )


# --------------------------------------------------
# 14. RUN CLEANING
# --------------------------------------------------

if st.button("Clean Dataset", type="primary"):

    with st.spinner("Cleaning your dataset..."):

        cleaned_df, cleaning_log = clean_dataset(
            df,
            remove_duplicates=remove_duplicates,
            trim_text=trim_text,
            fill_missing=fill_missing,
            numeric_strategy=numeric_strategy,
            categorical_strategy=categorical_strategy
        )

        st.session_state["cleaned_df"] = cleaned_df
        st.session_state["cleaning_log"] = cleaning_log
        st.session_state["cleaned_file_key"] = file_key

    st.success("Cleaning process completed successfully!")


# --------------------------------------------------
# 15. DISPLAY CLEANED DATASET
# --------------------------------------------------

cleaned_df = st.session_state.get("cleaned_df")

cleaned_file_key = st.session_state.get(
    "cleaned_file_key"
)

if (
    cleaned_df is not None
    and cleaned_file_key == file_key
):

    st.header("8. Cleaned Dataset")

    st.dataframe(
        cleaned_df.head(10),
        use_container_width=True
    )

    st.subheader("Cleaning Log")

    cleaning_log = st.session_state.get(
        "cleaning_log",
        []
    )

    if cleaning_log:

        for entry in cleaning_log:
            st.write(f"✅ {entry}")

    else:
        st.info(
            "No cleaning operations were selected."
        )


    # --------------------------------------------------
    # 16. BEFORE AND AFTER COMPARISON
    # --------------------------------------------------

    st.subheader("Before vs After Cleaning")

    original_quality = get_data_quality_report(df)

    cleaned_quality = get_data_quality_report(cleaned_df)

    before_col, after_col = st.columns(2)

    with before_col:

        st.markdown("### Original Dataset")

        st.metric(
            "Rows",
            f"{original_quality['total_rows']:,}"
        )

        st.metric(
            "Missing Values",
            f"{original_quality['total_missing_values']:,}"
        )

        st.metric(
            "Duplicate Rows",
            f"{original_quality['duplicate_rows']:,}"
        )

    with after_col:

        st.markdown("### Cleaned Dataset")

        st.metric(
            "Rows",
            f"{cleaned_quality['total_rows']:,}"
        )

        st.metric(
            "Missing Values",
            f"{cleaned_quality['total_missing_values']:,}"
        )

        st.metric(
            "Duplicate Rows",
            f"{cleaned_quality['duplicate_rows']:,}"
        )


    # --------------------------------------------------
    # 17. DOWNLOAD CLEANED DATASET
    # --------------------------------------------------

    st.subheader("Download Results")

    csv_data = cleaned_df.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        label="Download Cleaned Dataset (CSV)",
        data=csv_data,
        file_name="cleaned_dataset.csv",
        mime="text/csv"
    )

# --------------------------------------------------
# 18. AUTOMATED KPI GENERATION
# --------------------------------------------------

st.divider()

st.header("9. Automated Business KPIs")

# Use cleaned dataset if available
if (
    st.session_state.get("cleaned_df") is not None
    and st.session_state.get("cleaned_file_key") == file_key
):

    kpi_df = st.session_state["cleaned_df"]

    st.info(
        "KPIs are calculated using the cleaned dataset."
    )

else:

    kpi_df = df

    st.info(
        "KPIs are calculated using the original dataset."
    )

# Calculate KPIs
kpi_results = get_kpi_summary(kpi_df)

if not kpi_results.empty:

    # ----------------------------------------------
    # KPI CARDS
    # ----------------------------------------------

    kpi_columns = st.columns(
        min(len(kpi_results), 4)
    )

    for index, row in kpi_results.iterrows():

        column_index = index % 4

        with kpi_columns[column_index]:

            value = row["Value"]

            if row["Unit"] == "currency":

                display_value = f"{value:,.2f}"

            elif row["Unit"] == "percentage":

                display_value = f"{value:.2f}%"

            else:

                display_value = f"{value:,.0f}"

            st.metric(
                row["KPI"],
                display_value
            )

    # ----------------------------------------------
    # KPI TABLE
    # ----------------------------------------------

    st.subheader("KPI Details")

    st.dataframe(
        kpi_results,
        use_container_width=True
    )

else:

    st.info(
        "No business KPIs could be automatically "
        "identified from this dataset."
    )

# --------------------------------------------------
# 19. ADVANCED EXPLORATORY DATA ANALYSIS
# --------------------------------------------------

st.divider()

st.header("10. Advanced Exploratory Data Analysis")

# Use cleaned data for analysis if cleaning has been
# performed on the currently uploaded file.
# Otherwise, use the original uploaded dataset.

if (
    st.session_state.get("cleaned_df") is not None
    and st.session_state.get("cleaned_file_key") == file_key
):
    analysis_df = st.session_state["cleaned_df"]

    st.info(
        "Advanced EDA is using your cleaned dataset."
    )

else:
    analysis_df = df

    st.info(
        "Advanced EDA is using your original dataset."
    )


# Identify columns from the selected analysis dataset.

eda_numeric_columns = analysis_df.select_dtypes(
    include="number"
).columns.tolist()

eda_categorical_columns = analysis_df.select_dtypes(
    include=["object", "category", "bool", "string"]
).columns.tolist()

eda_datetime_columns = analysis_df.select_dtypes(
    include=["datetime", "datetimetz"]
).columns.tolist()


# --------------------------------------------------
# 19A. OUTLIER DETECTION
# --------------------------------------------------

st.subheader("A. Outlier Detection")

if eda_numeric_columns:

    outlier_report = detect_outliers_iqr(analysis_df)

    if not outlier_report.empty:

        st.write(
            "Potential outliers detected using the IQR method."
        )

        st.dataframe(
            outlier_report,
            use_container_width=True
        )

        selected_outlier_column = st.selectbox(
            "Select a column to visualize outliers",
            eda_numeric_columns,
            key="outlier_column"
        )

        fig = px.box(
            analysis_df,
            y=selected_outlier_column,
            title=f"Outlier Analysis: {selected_outlier_column}",
            points="outliers"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:
        st.info("No numeric data available for outlier detection.")

else:
    st.info("No numeric columns found.")


# --------------------------------------------------
# 19B. CORRELATION ANALYSIS
# --------------------------------------------------

st.subheader("B. Correlation Analysis")

correlation_matrix = calculate_correlation(analysis_df)

if correlation_matrix is not None:

    fig = px.imshow(
        correlation_matrix,
        text_auto=".2f",
        aspect="auto",
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
        title="Correlation Heatmap"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.write("Correlation Matrix")

    st.dataframe(
        correlation_matrix,
        use_container_width=True
    )

else:
    st.info(
        "At least two numeric columns are required "
        "for correlation analysis."
    )


# --------------------------------------------------
# 19C. DISTRIBUTION ANALYSIS
# --------------------------------------------------

st.subheader("C. Distribution Analysis")

if eda_numeric_columns:

    distribution_column = st.selectbox(
        "Select a numeric column",
        eda_numeric_columns,
        key="distribution_column"
    )

    distribution_summary = get_distribution_summary(
        analysis_df,
        distribution_column
    )

    if distribution_summary is not None:

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "Mean",
                f"{distribution_summary['Mean']:,.2f}"
            )

            st.metric(
                "Median",
                f"{distribution_summary['Median']:,.2f}"
            )

        with col2:
            st.metric(
                "Minimum",
                f"{distribution_summary['Minimum']:,.2f}"
            )

            st.metric(
                "Maximum",
                f"{distribution_summary['Maximum']:,.2f}"
            )

        with col3:
            st.metric(
                "Standard Deviation",
                f"{distribution_summary['Standard Deviation']:,.2f}"
            )

            st.metric(
                "Skewness",
                f"{distribution_summary['Skewness']:,.2f}"
            )

        distribution_chart = st.selectbox(
            "Choose distribution chart",
            ["Histogram", "Box Plot"],
            key="distribution_chart"
        )

        if distribution_chart == "Histogram":

            fig = px.histogram(
                analysis_df,
                x=distribution_column,
                title=f"Distribution of {distribution_column}",
                marginal="box"
            )

        else:

            fig = px.box(
                analysis_df,
                y=distribution_column,
                title=f"Box Plot of {distribution_column}"
            )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:
        st.info("No valid numeric values are available.")

else:
    st.info("No numeric columns found.")


# --------------------------------------------------
# 19D. CATEGORICAL ANALYSIS
# --------------------------------------------------

st.subheader("D. Categorical Analysis")

if eda_categorical_columns:

    selected_category = st.selectbox(
        "Select a categorical column",
        eda_categorical_columns,
        key="eda_category"
    )

    category_report = analyze_categorical_column(
        analysis_df,
        selected_category
    )

    st.dataframe(
        category_report.head(20),
        use_container_width=True
    )

    fig = px.bar(
        category_report.head(20),
        x="Category",
        y="Count",
        title=f"Category Distribution: {selected_category}",
        text="Count"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

else:
    st.info("No categorical columns found.")



# --------------------------------------------------
# 19E. NUMERIC RELATIONSHIP ANALYSIS
# --------------------------------------------------

st.subheader("E. Relationship Analysis")

# Keep numeric columns that have more than one distinct value.
relationship_numeric_columns = [
    column
    for column in eda_numeric_columns
    if analysis_df[column].nunique(dropna=True) > 1
]

if len(relationship_numeric_columns) >= 2:

    col1, col2 = st.columns(2)

    with col1:
        x_column = st.selectbox(
            "Select X-axis column",
            relationship_numeric_columns,
            key="relationship_x"
        )

    # Do not allow the same column on both axes.
    y_options = [
        column
        for column in relationship_numeric_columns
        if column != x_column
    ]

    with col2:
        y_column = st.selectbox(
            "Select Y-axis column",
            y_options,
            key="relationship_y"
        )

    # Prepare selected columns.
    relationship_df = analysis_df[
        [x_column, y_column]
    ].copy()

    # Ensure both columns contain numeric values.
    relationship_df[x_column] = pd.to_numeric(
        relationship_df[x_column],
        errors="coerce"
    )

    relationship_df[y_column] = pd.to_numeric(
        relationship_df[y_column],
        errors="coerce"
    )

    # Remove infinite and missing values.
    relationship_df = relationship_df.replace(
        [float("inf"), float("-inf")],
        float("nan")
    ).dropna()

    if (
        not relationship_df.empty
        and relationship_df[x_column].nunique() > 1
        and relationship_df[y_column].nunique() > 1
    ):

        # Scatter plot without the OLS dependency.
        fig = px.scatter(
            relationship_df,
            x=x_column,
            y=y_column,
            title=f"{x_column} vs {y_column}"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        # Calculate Pearson correlation.
        correlation_value = relationship_df[
            [x_column, y_column]
        ].corr().iloc[0, 1]

        st.metric(
            "Pearson Correlation",
            f"{correlation_value:.3f}"
            if pd.notna(correlation_value)
            else "Not available"
        )

    else:
        st.info(
            "Insufficient valid numeric data for "
            "relationship analysis."
        )

elif len(relationship_numeric_columns) == 1:

    st.info(
        "Only one usable numeric column was found. "
        "Relationship analysis requires at least two "
        "numeric columns."
    )

else:

    st.info(
        "No suitable numeric columns were found "
        "for relationship analysis."
    )



# --------------------------------------------------
# 19F. TIME TREND ANALYSIS
# --------------------------------------------------

st.subheader("F. Time Trend Analysis")

if eda_datetime_columns and eda_numeric_columns:

    col1, col2 = st.columns(2)

    with col1:

        selected_date = st.selectbox(
            "Select a date column",
            eda_datetime_columns,
            key="trend_date"
        )

    with col2:

        selected_value = st.selectbox(
            "Select a numeric metric",
            eda_numeric_columns,
            key="trend_value"
        )

    frequency_option = st.selectbox(
        "Select time frequency",
        ["Daily", "Weekly", "Monthly", "Quarterly"],
        key="trend_frequency"
    )

    frequency_mapping = {
        "Daily": "D",
        "Weekly": "W",
        "Monthly": "M",
        "Quarterly": "Q"
    }

    trend_data = get_time_trend(
        analysis_df,
        selected_date,
        selected_value,
        frequency=frequency_mapping[frequency_option]
    )

    if not trend_data.empty:

        fig = px.line(
            trend_data,
            x="Period",
            y=selected_value,
            markers=True,
            title=f"{selected_value} Trend Over Time"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.dataframe(
            trend_data,
            use_container_width=True
        )

    else:
        st.info(
            "No valid date and numeric values were found."
        )

else:
    st.info(
        "Time trend analysis requires at least one "
        "datetime column and one numeric column. "
        "Date columns stored as text are not yet "
        "automatically detected."
    )


# --------------------------------------------------
# 20. AUTOMATED BUSINESS INSIGHTS
# --------------------------------------------------

st.divider()

st.header("11. Automated Business Insights")

st.write(
    "The platform analyzes the dataset and identifies "
    "important business patterns, data-quality issues, "
    "anomalies, and potential areas for investigation."
)

# --------------------------------------------------
# SELECT DATASET
# --------------------------------------------------

if (
    st.session_state.get("cleaned_df") is not None
    and st.session_state.get("cleaned_file_key") == file_key
):

    insights_df = st.session_state["cleaned_df"]

    st.info(
        "Business insights are generated using the cleaned dataset."
    )

else:

    insights_df = df

    st.info(
        "Business insights are generated using the original dataset."
    )


# --------------------------------------------------
# GENERATE BUSINESS INSIGHTS
# --------------------------------------------------

insight_results = generate_business_insights(
    insights_df
)


# -------------------------------------------------
# RANK AND PRIORITIZE INSIGHTS
# -------------------------------------------------

ranked_insights = rank_business_insights(
    insight_results,
    top_n=8
)


# --------------------------------------------------
# DISPLAY BUSINESS INSIGHTS
# --------------------------------------------------

if not insight_results.empty:

    # ---------------------------------------------
    # INSIGHT SUMMARY
    # ---------------------------------------------

    high_priority = (
        insight_results["Priority"]
        .eq("High")
        .sum()
    )

    medium_priority = (
        insight_results["Priority"]
        .eq("Medium")
        .sum()
    )

    low_priority = (
        insight_results["Priority"]
        .eq("Low")
        .sum()
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "High Priority",
            int(high_priority)
        )

    with col2:
        st.metric(
            "Medium Priority",
            int(medium_priority)
        )

    with col3:
        st.metric(
            "Low Priority",
            int(low_priority)
        )

    with col4:
        st.metric(
            "Total Insights",
            len(insight_results)
        )


    # ----------------------------------------------
    # KEY FINDINGS
    # ----------------------------------------------

    st.subheader("Key Findings")

    st.caption(
        "Showing the highest-ranked business findings "
        "based on priority and business relevance."
    )

    for _, row in ranked_insights.iterrows():

        if row["Priority"] == "High":
            icon = "🔴"

        elif row["Priority"] == "Medium":
            icon = "🟠"

        else:
            icon = "🟢"

        st.markdown(
            f"### {icon} #{row['Rank']} {row['Type']}"
        )

        st.write(
            f"**Insight:** {row['Insight']}"
        )

        st.write(
            f"**Recommendation:** {row['Recommendation']}"
        )

        st.write(
            f"**Insight Score:** {row['Insight Score']}/100"
        )

        st.divider()


    # ----------------------------------------------
    # RANKED INSIGHT TABLE
    # ----------------------------------------------

    st.subheader("Ranked Insight Summary")

    st.dataframe(
        ranked_insights,
        use_container_width=True
    )

else:

    st.info(
        "No significant business insights were identified "
        "from the available dataset."
    )


# --------------------------------------------------
# 21. BUSINESS PROBLEM & RECOMMENDATIONS
# --------------------------------------------------

st.divider()

st.header("12. Business Problem & Recommendations")

st.write(
    "This section converts analytical findings into "
    "a business problem statement, potential business "
    "impact, and actionable recommendations."
)

if not ranked_insights.empty:

    # ----------------------------------------------
    # BUSINESS PROBLEM
    # ----------------------------------------------

    problem_statement = generate_problem_statement(
        ranked_insights
    )

    st.subheader("🎯 Business Problem")

    st.info(problem_statement)


    # ----------------------------------------------
    # BUSINESS IMPACT
    # ----------------------------------------------

    business_impact = generate_business_impact(
    insight_results
    )
    
    st.subheader("📊 Potential Business Impact")

    st.write(business_impact)


    # ----------------------------------------------
    # RECOMMENDATIONS
    # ----------------------------------------------

    recommendation_results = generate_recommendations(
        ranked_insights
    )

    if (
        recommendation_results is not None
        and not recommendation_results.empty
    ):

        st.subheader("💡 Recommended Actions")

        for _, row in recommendation_results.iterrows():

            if row["Priority"] == "High":
                priority_icon = "🔴"

            elif row["Priority"] == "Medium":
                priority_icon = "🟠"

            else:
                priority_icon = "🟢"

            st.markdown(
                f"### {priority_icon} "
                f"{row['Business Area']}"
            )

            st.write(
                f"**Finding:** {row['Finding']}"
            )

            st.write(
                f"**Recommended Action:** "
                f"{row['Recommended Action']}"
            )

            st.write(
                f"**Priority:** {row['Priority']}"
            )

            st.divider()


        st.subheader("Recommendation Summary")

        st.dataframe(
            recommendation_results,
            use_container_width=True
        )

    else:

        st.info(
            "No recommendations could be generated "
            "from the available findings."
        )

else:

    st.info(
        "Business problem statements and recommendations "
        "will appear when relevant insights are identified."
    )



# --------------------------------------------------
# 22. FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Current version: Dataset profiling, automated data cleaning, "
    "business KPI generation, advanced exploratory data analysis, "
    "automated business insights, insight prioritization, "
    "and recommendation generation."
)
