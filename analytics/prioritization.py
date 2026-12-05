

import pandas as pd


# --------------------------------------------------
# 1. INSIGHT PRIORITY SCORING
# --------------------------------------------------

def calculate_insight_score(row):

    priority_scores = {
        "High": 80,
        "Medium": 60,
        "Low": 40
    }

    relevance_scores = {
        "Profitability": 15,
        "Financial Performance": 15,
        "Anomaly": 12,
        "Data Quality": 12,
        "Customer/Product Concentration": 10,
        "Volume": 8,
        "Distribution": 5
    }

    priority = str(row["Priority"])
    insight_type = str(row["Type"])

    base_score = priority_scores.get(priority, 40)

    relevance_score = relevance_scores.get(
        insight_type, 5
    )

    total_score = min(
        base_score + relevance_score,
        100
    )

    return total_score


# --------------------------------------------------
# 2. RANK BUSINESS INSIGHTS
# --------------------------------------------------

def rank_business_insights(insight_results, top_n=8):

    if insight_results is None or insight_results.empty:
        return pd.DataFrame()

    ranked_df = insight_results.copy()

    # Verify required columns
    required_columns = ["Priority", "Type"]

    for column in required_columns:
        if column not in ranked_df.columns:
            raise ValueError(
                f"Missing required column: {column}"
            )

    # IMPORTANT: Generate Insight Score column
    ranked_df["Insight Score"] = ranked_df.apply(
        calculate_insight_score,
        axis=1
    )

    # Sort by score
    ranked_df = ranked_df.sort_values(
        by="Insight Score",
        ascending=False
    )

    ranked_df = ranked_df.reset_index(drop=True)

    # Add ranking
    ranked_df.insert(
        0,
        "Rank",
        range(1, len(ranked_df) + 1)
    )

    # Return top-ranked insights
    return ranked_df.head(top_n)
