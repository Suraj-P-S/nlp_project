import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import argparse
import os

def plot_entity_trend(entity, out_path="outputs/charts/trend.png"):
    # Connect to the database
    conn = sqlite3.connect("data/papers.db")
    
    # Query abstracts and publication times
    df = pd.read_sql_query(
        "SELECT publish_time, abstract FROM papers WHERE abstract IS NOT NULL",
        conn
    )
    conn.close()

    # Convert publish_time to year-month period
    df['ym'] = pd.to_datetime(df['publish_time'], errors='coerce').dt.to_period('M')
    df = df.dropna(subset=['ym'])

    # Check if the entity is mentioned in the abstract
    df['has_entity'] = df['abstract'].str.contains(entity, case=False, na=False)

    # Count number of mentions per month
    counts = df.groupby('ym')['has_entity'].sum().sort_index()

    # Convert period index back to timestamps for plotting
    counts.index = counts.index.to_timestamp()

    # Ensure output directory exists
    os.makedirs(os.path.dirname(out_path), exist_ok=True)

    # Plot the time series
    counts.plot(title=f"Mentions of '{entity}' over time", figsize=(10,5))
    plt.xlabel("Month")
    plt.ylabel("Mentions (count)")
    plt.tight_layout()
    plt.savefig(out_path)
    print(f"Saved plot to: {out_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("entity", type=str, help="Name of the entity to plot")
    parser.add_argument("--out", type=str, default=None, help="Path to save the plot image")
    args = parser.parse_args()

    out_path = args.out or f"outputs/charts/{args.entity}_trend.png"
    plot_entity_trend(args.entity, out_path)
