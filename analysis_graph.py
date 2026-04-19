import sqlite3
import pandas as pd
import matplotlib.pyplot as plt


# ===============================
# DATABASE PATH
# ===============================
DB_PATH = "jobs.db"


# ===============================
# LOAD JOB DATA FROM DATABASE
# ===============================
def load_jobs():
    conn = sqlite3.connect(DB_PATH)

    df = pd.read_sql_query("""
        SELECT title, company, location,
               fraud_status, fraud_score,
               match_score, fetched_at
        FROM jobs
    """, conn)

    conn.close()
    return df


# ===============================
# GRAPH 1: Fake vs Real Jobs
# ===============================
def plot_fake_vs_real(df):
    counts = df["fraud_status"].value_counts()

    plt.figure(figsize=(6, 4))
    bars = plt.bar(counts.index, counts.values)

    for bar in bars:
        plt.text(bar.get_x() + bar.get_width()/2,
                 bar.get_height()+1,
                 str(int(bar.get_height())),
                 ha="center")

    plt.title("Fake vs Real Job Postings")
    plt.xlabel("Job Category")
    plt.ylabel("Number of Jobs")
    plt.grid(axis="y", linestyle="--", alpha=0.6)

    plt.tight_layout()
    plt.savefig("1_fake_vs_real.png", dpi=300)
    plt.show()


# ===============================
# GRAPH 2: Match Score Distribution
# ===============================
def plot_match_score(df):
    plt.figure(figsize=(7, 4))

    plt.hist(df["match_score"], bins=10)

    plt.title("Skill Match Score Distribution")
    plt.xlabel("Match Score (%)")
    plt.ylabel("Number of Jobs")
    plt.grid(axis="y", linestyle="--", alpha=0.6)

    plt.tight_layout()
    plt.savefig("2_match_score_distribution.png", dpi=300)
    plt.show()


# ===============================
# GRAPH 3: Fraud Score Distribution
# ===============================
def plot_fraud_score(df):
    plt.figure(figsize=(7, 4))

    plt.hist(df["fraud_score"], bins=10)

    plt.title("Fraud Score Distribution")
    plt.xlabel("Fraud Probability")
    plt.ylabel("Number of Jobs")
    plt.grid(axis="y", linestyle="--", alpha=0.6)

    plt.tight_layout()
    plt.savefig("3_fraud_score_distribution.png", dpi=300)
    plt.show()


# ===============================
# GRAPH 4: Jobs by Country (US vs India)
# ===============================
def plot_country_distribution(df):
    # Detect US/India jobs from location text
    df["country"] = df["location"].apply(
        lambda x: "India" if "IN" in str(x) or "India" in str(x)
        else "USA"
    )

    counts = df["country"].value_counts()

    plt.figure(figsize=(6, 4))
    plt.bar(counts.index, counts.values)

    plt.title("Jobs by Country (USA vs India)")
    plt.xlabel("Country")
    plt.ylabel("Number of Jobs")
    plt.grid(axis="y", linestyle="--", alpha=0.6)

    plt.tight_layout()
    plt.savefig("4_jobs_by_country.png", dpi=300)
    plt.show()


# ===============================
# GRAPH 5: Top Job Locations
# ===============================
def plot_top_locations(df):
    top_locations = df["location"].value_counts().head(8)

    plt.figure(figsize=(8, 5))
    plt.barh(top_locations.index, top_locations.values)

    plt.title("Top Job Locations")
    plt.xlabel("Number of Jobs")
    plt.ylabel("Location")

    plt.tight_layout()
    plt.savefig("5_top_locations.png", dpi=300)
    plt.show()


# ===============================
# GRAPH 6: Top Job Titles
# ===============================
def plot_top_titles(df):
    top_titles = df["title"].value_counts().head(8)

    plt.figure(figsize=(8, 5))
    plt.barh(top_titles.index, top_titles.values)

    plt.title("Most Frequent Job Roles")
    plt.xlabel("Number of Listings")
    plt.ylabel("Job Title")

    plt.tight_layout()
    plt.savefig("6_top_job_titles.png", dpi=300)
    plt.show()


# ===============================
# GRAPH 7: Match Score Categories Pie Chart
# ===============================
def plot_match_categories(df):
    def category(score):
        if score < 40:
            return "Low Match"
        elif score < 70:
            return "Moderate Match"
        elif score < 90:
            return "High Match"
        return "Excellent Match"

    df["match_category"] = df["match_score"].apply(category)

    counts = df["match_category"].value_counts()

    plt.figure(figsize=(6, 6))
    plt.pie(counts.values, labels=counts.index, autopct="%1.1f%%")

    plt.title("Match Score Category Breakdown")

    plt.tight_layout()
    plt.savefig("7_match_category_pie.png", dpi=300)
    plt.show()


# ===============================
# MAIN EXECUTION
# ===============================
if __name__ == "__main__":

    print("📌 Loading jobs from database...")
    df = load_jobs()

    if df.empty:
        print("⚠ Database empty. Run Flask app and fetch jobs first.")
    else:
        print("✅ Jobs loaded successfully!")

        print("\n📊 Generating IEEE Graphs...\n")

        plot_fake_vs_real(df)
        plot_match_score(df)
        plot_fraud_score(df)
        plot_country_distribution(df)
        plot_top_locations(df)
        plot_top_titles(df)
        plot_match_categories(df)

        print("\n✅ ALL graphs generated successfully!")
        print("📂 Saved as PNG files (300 DPI) for IEEE paper.")
