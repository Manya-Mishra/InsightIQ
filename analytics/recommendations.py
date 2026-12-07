import pandas as pd


# --------------------------------------------------
# 1. GENERATE BUSINESS PROBLEM
# --------------------------------------------------

def generate_problem_statement(insight_results):

    if insight_results.empty:
        return (
            "No significant business problem could be "
            "identified from the available analytical results."
        )

    high_priority = insight_results[
        insight_results["Priority"] == "High"
    ]

    medium_priority = insight_results[
        insight_results["Priority"] == "Medium"
    ]

    if not high_priority.empty:

        main_issue = high_priority.iloc[0]

        problem_statement = (
            f"The analysis identified a high-priority "
            f"{main_issue['Type'].lower()} issue. "
            f"{main_issue['Insight']} "
            f"This area requires further investigation "
            f"to understand its potential impact on "
            f"business performance."
        )

        return problem_statement

    elif not medium_priority.empty:

        main_issue = medium_priority.iloc[0]

        problem_statement = (
            f"The analysis identified a potential "
            f"{main_issue['Type'].lower()} concern. "
            f"{main_issue['Insight']} "
            f"The business should investigate this pattern "
            f"and determine whether corrective action is required."
        )

        return problem_statement

    else:

        return (
            "The dataset does not currently show any "
            "high-risk business issues based on the "
            "available analytical indicators."
        )


# --------------------------------------------------
# 2. GENERATE BUSINESS IMPACT
# --------------------------------------------------


def generate_business_impact(insight_results):

    if insight_results is None or insight_results.empty:
        return (
            "Business impact cannot be determined because "
            "no significant analytical findings were identified."
        )

    required_columns = ["Priority", "Type"]

    for column in required_columns:
        if column not in insight_results.columns:
            raise ValueError(
                f"Missing required column: {column}"
            )

    total_findings = len(insight_results)

    high_priority_count = (
        insight_results["Priority"]
        .eq("High")
        .sum()
    )

    medium_priority_count = (
        insight_results["Priority"]
        .eq("Medium")
        .sum()
    )

    low_priority_count = (
        insight_results["Priority"]
        .eq("Low")
        .sum()
    )

    impact_parts = []

    impact_parts.append(
        f"The analysis identified {total_findings} findings "
        f"across {insight_results['Type'].nunique()} "
        "business insight categories."
    )

    if high_priority_count > 0:

        impact_parts.append(
            f"{high_priority_count} high-priority finding(s) "
            "require attention because they may affect "
            "business performance, data reliability, "
            "or operational decision-making."
        )

    if medium_priority_count > 0:

        impact_parts.append(
            f"{medium_priority_count} medium-priority finding(s) "
            "highlight potential areas for operational "
            "or analytical improvement."
        )

    if low_priority_count > 0:

        impact_parts.append(
            f"{low_priority_count} low-priority finding(s) "
            "represent opportunities for monitoring "
            "and continuous improvement."
        )

    impact_parts.append(
        "These findings indicate potential areas of business "
        "exposure. Actual financial losses or revenue impact "
        "cannot be quantified without supporting business data."
    )

    return " ".join(impact_parts)



# --------------------------------------------------
# 3. GENERATE RECOMMENDATIONS
# --------------------------------------------------

def generate_recommendations(insight_results):

    recommendations = []

    if insight_results.empty:
        return pd.DataFrame()

    for _, row in insight_results.iterrows():

        insight_type = str(
            row["Type"]
        ).lower()

        priority = row["Priority"]

        insight = row["Insight"]

        recommendation = row.get("Recommendation", "")


        if "data quality" in insight_type:

            action = (
                "Improve data collection and validation "
                "processes before downstream analysis."
            )

        elif "financial performance" in insight_type:

            action = (
                "Segment financial performance by relevant "
                "business dimensions such as product, category, "
                "customer, region, or time."
            )

        elif "profitability" in insight_type:

            action = (
                "Identify the products, customers, categories, "
                "or transactions responsible for negative "
                "profitability and review pricing, discounts, "
                "and associated costs."
            )

        elif "anomaly" in insight_type:

            action = (
                "Investigate unusual observations individually "
                "before deciding whether they should be removed "
                "or retained."
            )

        elif "concentration" in insight_type:

            action = (
                "Evaluate dependence on the dominant category "
                "and identify opportunities to diversify the "
                "business mix."
            )

        elif "distribution" in insight_type:

            action = (
                "Use median and distribution-based metrics "
                "alongside averages when evaluating performance."
            )

        elif "volume" in insight_type:

            action = (
                "Analyze volume patterns across important "
                "business segments to identify growth opportunities."
            )

        else:

            action = recommendation

        # Prefer the recommendation generated from the actual finding.
        # Use the predefined action only as a fallback.

        if pd.notna(recommendation) and str(recommendation).strip():
            action = str(recommendation).strip()

        recommendations.append({
            "Priority": priority,
            "Business Area": row["Type"],
            "Finding": insight,
            "Recommended Action": action
        })

    return pd.DataFrame(recommendations)