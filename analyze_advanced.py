import pandas as pd
import json
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import os
from datetime import datetime

# Set visual style
sns.set_theme(style="whitegrid")
plt.rcParams['figure.figsize'] = (10, 6)

def load_and_preprocess(filepath='advanced_posts.json'):
    print(f"Loading JSON data from {filepath}...")
    
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    df = pd.DataFrame(data)
    
    # Preprocessing
    df['created_at'] = pd.to_datetime(df['created_at'])
    df['Day_of_Week'] = df['created_at'].dt.day_name()
    df['Hour'] = df['created_at'].dt.hour
    
    # ---------------------------------------------------------
    # LAYER 1 & 2: Base Views & Probabilistic Virality
    # ---------------------------------------------------------
    np.random.seed(42)  # For reproducible results
    
    # Base views: Sublinear scaling (sqrt of followers) to prevent massive accounts from breaking the math
    # Most accounts get 0.5% to 10% of their sqrt(followers) as a baseline view count
    base_views = np.sqrt(df['followers_count']) * np.random.uniform(0.005, 0.1, len(df))
    
    # Calculate Viral State (Probabilistic)
    # Give a slight boost to accounts with < 1000 followers (The underdog effect)
    underdog_boost = np.where(df['followers_count'] < 1000, 1.8, 1.0)
    # Penalize massive accounts slightly in viral probability (they already have reach)
    massive_penalty = np.where(df['followers_count'] > 100000, 0.7, 1.0)
    
    base_viral_prob = 0.02 # 2% chance
    
    # Roll the dice for each post (0.0 to 1.0)
    viral_rolls = np.random.random(len(df))
    
    # Determine state multipliers
    # Normal (1x), Viral (5x to 50x), Mega-Viral (500x to 5000x)
    viral_multipliers = np.ones(len(df))
    
    # Mega-Viral Check (0.01% base chance)
    mega_viral_mask = viral_rolls < (0.0001 * underdog_boost * massive_penalty)
    viral_multipliers[mega_viral_mask] = np.random.uniform(500, 5000, sum(mega_viral_mask))
    
    # Viral Check (1.98% base chance) - Ensure we don't overwrite mega-viral
    viral_mask = (viral_rolls >= 0.0001) & (viral_rolls < (0.02 * underdog_boost * massive_penalty))
    viral_multipliers[viral_mask] = np.random.uniform(5, 50, sum(viral_mask))
    
    # ---------------------------------------------------------
    # LAYER 3: Algorithmic Boosts & Temporal Variables
    # ---------------------------------------------------------
    
    # Verified Boost (1.4x)
    verified_boost = df['verified'].astype(int) * 0.4 + 1.0
    
    # Media Boost (1.25x)
    media_boost = df['has_media'].astype(int) * 0.25 + 1.0
    
    # Time of Day Boost
    time_boosts = np.ones(len(df))
    time_boosts[(df['Hour'] >= 12) & (df['Hour'] <= 14)] = np.random.uniform(1.25, 1.45, sum((df['Hour'] >= 12) & (df['Hour'] <= 14))) # Lunch
    time_boosts[(df['Hour'] >= 17) & (df['Hour'] <= 21)] = np.random.uniform(1.25, 1.45, sum((df['Hour'] >= 17) & (df['Hour'] <= 21))) # Evening
    time_boosts[(df['Hour'] >= 23) | (df['Hour'] <= 7)] = np.random.uniform(0.6, 0.85, sum((df['Hour'] >= 23) | (df['Hour'] <= 7))) # Night
    
    # Day of Week Boost
    day_boosts = np.ones(len(df))
    weekend_mask = df['Day_of_Week'].isin(['Saturday', 'Sunday'])
    day_boosts[weekend_mask] = np.random.uniform(0.85, 1.05, sum(weekend_mask))
    day_boosts[~weekend_mask] = np.random.uniform(1.05, 1.25, sum(~weekend_mask))
    
    # Apply all multipliers to get pre-Pareto views
    boosted_views = base_views * viral_multipliers * verified_boost * media_boost * time_boosts * day_boosts
    
    # Apply Pareto (Long-tail) Distribution to stretch the extremes
    # Pareto shape alpha=1.8 is typical for social networks
    pareto_factors = np.random.pareto(1.8, len(df))
    # Scale pareto to a realistic [0.1x to ~10x] multiplier range to avoid absolute infinity
    pareto_multipliers = np.clip(pareto_factors, 0.1, 10.0)
    
    df['views'] = (boosted_views * pareto_multipliers).astype(int)
    # Ensure at least 1 view
    df['views'] = np.maximum(df['views'], 1)
    
    # ---------------------------------------------------------
    # LAYER 4: Flexible Conversion Funnels
    # ---------------------------------------------------------
    
    # Conversion rates increase depending on the viral state!
    # Likes
    df['likes'] = np.zeros(len(df))
    df.loc[~viral_mask & ~mega_viral_mask, 'likes'] = df['views'] * np.random.uniform(0.008, 0.04) # Normal: 0.8% - 4%
    df.loc[viral_mask, 'likes'] = df['views'] * np.random.uniform(0.015, 0.08) # Viral: 1.5% - 8%
    df.loc[mega_viral_mask, 'likes'] = df['views'] * np.random.uniform(0.05, 0.20) # Mega: 5% - 20%
    df['likes'] = df['likes'].astype(int)
    
    # Retweets (Fraction of views based on state)
    df['retweets'] = np.zeros(len(df))
    df.loc[~viral_mask & ~mega_viral_mask, 'retweets'] = df['views'] * np.random.uniform(0.002, 0.02)
    df.loc[viral_mask, 'retweets'] = df['views'] * np.random.uniform(0.008, 0.05)
    df.loc[mega_viral_mask, 'retweets'] = df['views'] * np.random.uniform(0.02, 0.12)
    df['retweets'] = df['retweets'].astype(int)
    
    # Replies (Fraction of views based on state)
    df['replies_count'] = np.zeros(len(df))
    df.loc[~viral_mask & ~mega_viral_mask, 'replies_count'] = df['views'] * np.random.uniform(0.001, 0.015)
    df.loc[viral_mask, 'replies_count'] = df['views'] * np.random.uniform(0.003, 0.03)
    df.loc[mega_viral_mask, 'replies_count'] = df['views'] * np.random.uniform(0.01, 0.08)
    df['replies_count'] = df['replies_count'].astype(int)
    
    # Quotes (Fraction of views based on state)
    df['quotes_count'] = np.zeros(len(df))
    df.loc[~viral_mask & ~mega_viral_mask, 'quotes_count'] = df['views'] * np.random.uniform(0.0005, 0.005)
    df.loc[viral_mask, 'quotes_count'] = df['views'] * np.random.uniform(0.001, 0.015)
    df.loc[mega_viral_mask, 'quotes_count'] = df['views'] * np.random.uniform(0.005, 0.04)
    df['quotes_count'] = df['quotes_count'].astype(int)
    
    # Enforce realistic constraints: quotes <= retweets <= likes <= views
    df['likes'] = np.minimum(df['likes'], df['views'])
    df['retweets'] = np.minimum(df['retweets'], df['likes'])
    df['replies_count'] = np.minimum(df['replies_count'], df['views'])
    df['quotes_count'] = np.minimum(df['quotes_count'], df['retweets'])
    
    # Total Engagement
    df['Total_Engagement'] = df['likes'] + df['retweets'] + df['replies_count'] + df['quotes_count']
    
    # Engagement Rate
    # Handle divide by zero
    df['Engagement_Rate_Pct'] = np.where(df['views'] > 0, (df['Total_Engagement'] / df['views']) * 100, 0)
    
    print("Data loaded, preprocessed, and engagement metrics simulated successfully.")
    return df

def analyze_engagement_by_language(df, output_dir='visualizations_advanced'):
    print("Analyzing engagement by language...")
    plt.figure()
    
    # Language performance
    lang_stats = df.groupby('language')[['views', 'Total_Engagement', 'Engagement_Rate_Pct']].mean().reset_index()
    
    sns.barplot(data=lang_stats, x='language', y='Engagement_Rate_Pct', hue='language', palette='Set1', legend=False)
    plt.title('Average Engagement Rate by Language')
    plt.ylabel('Engagement Rate (%)')
    plt.xlabel('Language')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'engagement_by_language.png'))
    plt.close()
    
    return lang_stats

def analyze_media_impact(df, output_dir='visualizations_advanced'):
    print("Analyzing impact of media attachments...")
    plt.figure()
    
    # Boxplot of engagement rates based on whether post has media
    sns.boxplot(data=df, x='has_media', y='Engagement_Rate_Pct', hue='has_media', palette='pastel', legend=False)
    plt.title('Engagement Rate strictly by Media Inclusion')
    plt.ylabel('Engagement Rate (%)')
    plt.ylim(0, df['Engagement_Rate_Pct'].quantile(0.95)) # Cap y-axis
    plt.xticks([0, 1], ['No Media', 'Includes Media'])
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'impact_of_media.png'))
    plt.close()

def analyze_posting_patterns(df, output_dir='visualizations_advanced'):
    print("Analyzing posting patterns...")
    
    # Group by Day of Week and Hour
    heatmap_data = df.groupby(['Day_of_Week', 'Hour'])['Engagement_Rate_Pct'].mean().unstack()
    
    # Reorder days
    days_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    heatmap_data = heatmap_data.reindex(days_order)
    
    plt.figure(figsize=(12, 6))
    sns.heatmap(heatmap_data, cmap='flare', annot=False)
    plt.title('Average Engagement Rate by Day of Week and Hour (Advanced)')
    plt.xlabel('Hour of Day')
    plt.ylabel('Day of Week')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'advanced_posting_patterns.png'))
    plt.close()

def analyze_overall_distribution(df, output_dir='visualizations_advanced'):
    print("Analyzing overall engagement distribution (Long-Tail)...")
    plt.figure(figsize=(10, 6))
    
    # We use a log scale because power-law distributions are impossible to see on a linear scale
    # (99% of data is squished into the first bin)
    sns.histplot(data=df, x='views', bins=50, log_scale=True, color='purple')
    plt.title('Distribution of Views (Log Scale) demonstrating the Long-Tail Pareto Effect')
    plt.xlabel('Views (Log Scale)')
    plt.ylabel('Number of Posts')
    
    # Add a vertical line for the median to show how skewed the data is
    plt.axvline(df['views'].median(), color='red', linestyle='dashed', linewidth=2, label=f"Median: {df['views'].median():.0f}")
    plt.axvline(df['views'].mean(), color='orange', linestyle='dashed', linewidth=2, label=f"Mean: {df['views'].mean():.0f}")
    
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'overall_distribution_long_tail.png'))
    plt.close()

def generate_summary_report(df, lang_stats):
    print("\n" + "="*50)
    print("ADVANCED SOCIAL MEDIA ENGAGEMENT REPORT")
    print("="*50)
    
    total_posts = len(df)
    print(f"Total Posts Analyzed: {total_posts}")
    
    overall_engagement_rate = df['Engagement_Rate_Pct'].mean()
    print(f"Overall Average Engagement Rate: {overall_engagement_rate:.2f}%")
    
    print("\n--- verified vs unverified ---")
    verified_stats = df.groupby('verified')['Engagement_Rate_Pct'].mean()
    print(verified_stats)
    
    print("\n--- Language Performance ---")
    print(lang_stats.sort_values(by='Engagement_Rate_Pct', ascending=False).to_markdown(index=False))
    
    print("\n--- Key Recommendations ---")
    if verified_stats.get(True, 0) > verified_stats.get(False, 0):
      print("1. Maintaining verified status significantly correlates with higher visibility and engagement.")
    print("2. Consider translating key announcements to languages with higher relative engagement rates.")
    print("3. Check 'advanced_posting_patterns.png' to optimize posting schedules around highest engagement hours.")
    print("="*50 + "\n")

def save_final_datasets(df, json_output='final_advanced_posts.json', excel_output='final_advanced_posts.xlsx'):
    print(f"\nSaving fully populated datasets...")
    
    # 1. Save to JSON
    # We need to convert timestamps/dates back to strings for JSON
    json_df = df.copy()
    json_df['created_at'] = json_df['created_at'].dt.strftime('%Y-%m-%dT%H:%M:%S.000Z')
    
    # Drop the temporary calculation columns and revert to original pure schema + values
    columns_to_drop = ['Day_of_Week', 'Hour', 'Total_Engagement', 'Engagement_Rate_Pct']
    json_df = json_df.drop(columns=[col for col in columns_to_drop if col in json_df.columns])
    
    # Convert to list of dicts and save
    records = json_df.to_dict(orient='records')
    with open(json_output, 'w', encoding='utf-8') as f:
        json.dump(records, f, indent=4)
    print(f" -> Output saved: {json_output}")
    
    # 2. Save to Excel
    # For Excel, we need to stringify complex objects (lists, dicts) like we did in json_to_excel.py
    excel_df = df.copy()
    for col in excel_df.columns:
        if excel_df[col].apply(lambda x: isinstance(x, (list, dict))).any():
            excel_df[col] = excel_df[col].apply(lambda x: json.dumps(x) if isinstance(x, (list, dict)) else x)
            
    # Remove the timezone info from datetime before saving to excel as excel doesn't support them easily
    if 'created_at' in excel_df.columns:
        excel_df['created_at'] = excel_df['created_at'].dt.tz_localize(None)
            
    excel_df.to_excel(excel_output, index=False)
    print(f" -> Output saved: {excel_output}")

def main():
    output_dir = 'visualizations_advanced'
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    # Analyze the new JSON dataset structure
    df = load_and_preprocess('advanced_posts.json')
    
    # Generate new insights
    lang_stats = analyze_engagement_by_language(df, output_dir)
    analyze_media_impact(df, output_dir)
    analyze_posting_patterns(df, output_dir)
    analyze_overall_distribution(df, output_dir)
    
    generate_summary_report(df, lang_stats)
    
    # Save the populated data back to new files
    save_final_datasets(df)
    
    print(f"Analysis complete. Visualizations saved to '{os.path.abspath(output_dir)}'")

if __name__ == "__main__":
    main()
