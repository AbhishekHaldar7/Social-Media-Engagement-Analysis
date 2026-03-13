import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

def generate_mock_data(num_records=1000, output_file='social_media_data.csv'):
    np.random.seed(42)
    random.seed(42)

    platforms = ['Twitter', 'Instagram', 'LinkedIn', 'Facebook']
    content_types = ['Image', 'Video', 'Text', 'Link', 'Carousel']
    
    # Start date 3 months ago
    start_date = datetime.now() - timedelta(days=90)
    
    data = []
    
    for i in range(num_records):
        # Generate random date and time
        post_datetime = start_date + timedelta(
            days=random.randint(0, 90),
            hours=random.randint(0, 23),
            minutes=random.randint(0, 59)
        )
        
        platform = random.choice(platforms)
        content_type = random.choice(content_types)
        
        # Base stats depending on platform and content type
        base_impressions = random.randint(500, 10000)
        
        # Add some bias based on content type
        if content_type == 'Video':
            base_impressions = int(base_impressions * 1.5)
        elif content_type in ['Image', 'Carousel']:
            base_impressions = int(base_impressions * 1.2)
            
        # Add some bias based on platform
        if platform == 'Instagram' and content_type in ['Video', 'Image']:
            base_impressions = int(base_impressions * 1.3)
        elif platform == 'LinkedIn' and content_type in ['Text', 'Link']:
            base_impressions = int(base_impressions * 1.2)
            
        # Generate engagement metrics (correlated with impressions but with randomness)
        likes_rate = random.uniform(0.01, 0.15)
        comments_rate = random.uniform(0.001, 0.05)
        shares_rate = random.uniform(0.001, 0.03)
        
        likes = int(base_impressions * likes_rate)
        comments = int(base_impressions * comments_rate)
        shares = int(base_impressions * shares_rate)
        
        # Add a few "viral" outliers
        if random.random() < 0.02:  # 2% chance of viral post
            base_impressions *= random.randint(5, 20)
            likes *= random.randint(3, 10)
            comments *= random.randint(3, 10)
            shares *= random.randint(5, 15)

        data.append({
            'Post_ID': f"P_{i:04d}",
            'Date': post_datetime.strftime('%Y-%m-%d'),
            'Time': post_datetime.strftime('%H:%M:%S'),
            'Platform': platform,
            'Content_Type': content_type,
            'Impressions': base_impressions,
            'Likes': likes,
            'Comments': comments,
            'Shares': shares
        })

    df = pd.DataFrame(data)
    
    # Ensure directory exists if needed (though we're saving to current dir)
    df.to_csv(output_file, index=False)
    print(f"Successfully generated {num_records} records to '{output_file}'")
    
    # Display sample
    print("\nSample Data:")
    print(df.head())

if __name__ == "__main__":
    generate_mock_data()
