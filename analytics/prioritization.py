
import pandas as pd


# --------------------------------------------------
# 1. INSIGHT PRIORITY SCORING
# --------------------------------------------------

def calculate_insight_score(row):
    """
    Calculate a transparent heuristic score
    between 0 and 100.
    """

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

def rank_business_insights(
    insight_results,
    top_n=8
):
    """
    Rank insights using priority and business relevance.
    Return the highest-ranked findings.
    """

    if insight_results is None or insight_results.empty:
        return pd.DataFrame()

    ranked_df = insight_results.copy()

    # Calculate scores
    ranked_df["Insight Score"] = ranked_df.apply(
        calculate_insight_score,
        axis=1
    )

    # Sort from highest to lowest score
    ranked_df = ranked_df.sort_values(
        by="Insight Score",
        ascending=False
    )

    # Assign ranking numbers
    ranked_df = ranked_df.reset_index(drop=True)

    ranked_df.insert(
        0,
        "Rank",
        range(1, len(ranked_df) + 1)
    )

    # Keep only the top findings
    ranked_df = ranked_df.head(top_n)

    return ranked_df
