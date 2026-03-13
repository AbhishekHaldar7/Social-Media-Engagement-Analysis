import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import os

# Set visual style
sns.set_theme(style="whitegrid")
plt.rcParams['figure.figsize'] = (10, 6)

def load_and_preprocess(filepath='social_media_data.csv'):
    print(f"Loading data from {filepath}...")
    df = pd.read_csv(filepath)
    
    # Preprocessing
    df['Date'] = pd.to_datetime(df['Date'])
    df['Day_of_Week'] = df['Date'].dt.day_name()
    
    # Calculate Engagement Metrics
    # Engagement = Likes + Comments + Shares
    df['Total_Engagement'] = df['Likes'] + df['Comments'] + df['Shares']
    
    # Engagement Rate = Total Engagement / Impressions * 100
    df['Engagement_Rate_Pct'] = (df['Total_Engagement'] / df['Impressions']) * 100
    
    print("Data loaded and preprocessed successfully.")
    return df

def analyze_engagement_by_platform(df, output_dir='visualizations'):
    print("Analyzing engagement by platform...")
    plt.figure()
    
    # Platform performance
    platform_stats = df.groupby('Platform')[['Impressions', 'Total_Engagement', 'Engagement_Rate_Pct']].mean().reset_index()
    
    sns.barplot(data=platform_stats, x='Platform', y='Engagement_Rate_Pct', hue='Platform', palette='viridis', legend=False)
    plt.title('Average Engagement Rate by Platform')
    plt.ylabel('Engagement Rate (%)')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'engagement_by_platform.png'))
    plt.close()
    
    return platform_stats

def analyze_content_types(df, output_dir='visualizations'):
    print("Analyzing content types...")
    plt.figure()
    
    # Content type performance across platforms
    sns.boxplot(data=df, x='Content_Type', y='Engagement_Rate_Pct', hue='Platform', palette='Set2')
    plt.title('Engagement Rate Distribution by Content Type and Platform')
    plt.ylabel('Engagement Rate (%)')
    # Limit y-axis to see the boxplot better usually, as outliers stretch it
    plt.ylim(0, df['Engagement_Rate_Pct'].quantile(0.95)) 
    plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'engagement_by_content_type.png'))
    plt.close()

def analyze_posting_patterns(df, output_dir='visualizations'):
    print("Analyzing posting patterns...")
    
    # Extract hour from Time
    df['Hour'] = pd.to_datetime(df['Time'], format='%H:%M:%S').dt.hour
    
    # Group by Day of Week and Hour
    heatmap_data = df.groupby(['Day_of_Week', 'Hour'])['Engagement_Rate_Pct'].mean().unstack()
    
    # Reorder days
    days_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    heatmap_data = heatmap_data.reindex(days_order)
    
    plt.figure(figsize=(12, 6))
    sns.heatmap(heatmap_data, cmap='YlGnBu', annot=False)
    plt.title('Average Engagement Rate by Day of Week and Hour')
    plt.xlabel('Hour of Day')
    plt.ylabel('Day of Week')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'posting_patterns_heatmap.png'))
    plt.close()

def generate_summary_report(df, platform_stats):
    print("\n" + "="*50)
    print("SOCIAL MEDIA ENGAGEMENT ANALYSIS REPORT")
    print("="*50)
    
    total_posts = len(df)
    print(f"Total Posts Analyzed: {total_posts}")
    
    overall_engagement_rate = df['Engagement_Rate_Pct'].mean()
    print(f"Overall Average Engagement Rate: {overall_engagement_rate:.2f}%")
    
    print("\n--- Platform Performance ---")
    print(platform_stats.sort_values(by='Engagement_Rate_Pct', ascending=False).to_markdown(index=False))
    
    best_platform = platform_stats.loc[platform_stats['Engagement_Rate_Pct'].idxmax()]['Platform']
    print(f"\nBest Performing Platform: {best_platform}")
    
    print("\n--- Content Performance ---")
    content_stats = df.groupby('Content_Type')['Engagement_Rate_Pct'].mean().sort_values(ascending=False)
    print(content_stats.reset_index().to_markdown(index=False))
    
    best_content = content_stats.index[0]
    print(f"\nMost Engaging Content Type: {best_content}")
    
    print("\n--- Key Recommendations ---")
    print(f"1. Focus content creation more heavily on '{best_content}' as it yields the highest average engagement.")
    print(f"2. Invest more resources into '{best_platform}' campaigns to leverage its high engagement rate.")
    print("3. Review the 'posting_patterns_heatmap.png' visualization to schedule posts during peak engagement hours.")
    print("="*50 + "\n")

def main():
    output_dir = 'visualizations'
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    df = load_and_preprocess()
    
    platform_stats = analyze_engagement_by_platform(df, output_dir)
    analyze_content_types(df, output_dir)
    analyze_posting_patterns(df, output_dir)
    
    generate_summary_report(df, platform_stats)
    
    print(f"Analysis complete. Visualizations saved to '{os.path.abspath(output_dir)}'")

if __name__ == "__main__":
    main()
