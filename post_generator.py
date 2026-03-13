import json
import random
import uuid
from datetime import datetime, timedelta

def generate_advanced_posts(num_records=5000, output_file='advanced_posts.json'):
    print(f"Generating {num_records} advanced post records...")
    
    # Base data pools
    usernames = ['elonmusk', 'tech_guru', 'data_nerd', 'coding_life', 'ai_enthusiast', 'startup_founder']
    display_names = ['Elon Musk', 'Tech Guru', 'Data Nerd', 'Coding Life', 'AI Enthusiast', 'Startup Founder']
    sources = ['Twitter for iPhone', 'Twitter Web App', 'Twitter for Android', 'TweetDeck']
    languages = ['en', 'es', 'fr', 'de']
    
    # Text templates to generate somewhat realistic looking text
    text_templates = [
        "Just launched a new project! 🚀 Check it out: {url}",
        "Thinking about the future of AI. It's going to be wild. #AI #Tech",
        "Coffee and coding. Name a better duo. ☕💻",
        "Working on some exciting updates right now.",
        "Can't believe it's already Friday! Have a great weekend everyone.",
        "Here is a hot take: {topic} is overrated.",
        "Learning a lot about {topic} today. Highly recommend looking into it.",
        "Anyone else having issues with the servers today?",
        "Amazing weather today! ☀️",
        "Just read an interesting paper on {topic}. Mind-blowing stuff."
    ]
    topics = ['Machine Learning', 'Web3', 'Quantum Computing', 'Python', 'React', 'Space Exploration']
    
    start_date = datetime.now() - timedelta(days=365) # Up to a year ago
    
    posts = []
    
    for i in range(num_records):
        # Generate timestamps
        post_datetime = start_date + timedelta(
            days=random.randint(0, 365),
            hours=random.randint(0, 23),
            minutes=random.randint(0, 59),
            seconds=random.randint(0, 59)
        )
        timestamp_ms = int(post_datetime.timestamp() * 1000)
        
        post_id = str(random.randint(1000000000000000000, 1999999999999999999))
        
        # User details
        user_idx = random.randint(0, len(usernames) - 1)
        username = usernames[user_idx]
        display_name = display_names[user_idx]
        user_id = str(random.randint(10000000, 99999999))
        
        # Content
        topic = random.choice(topics)
        is_link_post = random.random() < 0.3
        dummy_url = f"https://example.com/blog/{random.randint(100,999)}" if is_link_post else ""
        
        text = random.choice(text_templates).format(topic=topic, url=dummy_url).strip()
        
        has_media = random.random() < 0.4
        media = []
        if has_media:
            media.append({
                "type": random.choice(["photo", "video"]),
                "url": f"https://pbs.twimg.com/media/{uuid.uuid4().hex[:10]}.jpg",
                "width": random.choice([800, 1024, 1200]),
                "height": random.choice([600, 768, 675])
            })
            
        hashtags = []
        if "#" in text:
            hashtags = [word.strip("#") for word in text.split() if word.startswith("#")]
        elif random.random() < 0.2:
            hashtags = [random.choice(['Tech', 'News', 'Trending', 'Update'])]
            
        urls = [dummy_url] if is_link_post else []
        
        post = {
            # Core identity
            "post_id": post_id,
            "url": f"https://x.com/{username}/status/{post_id}",
            "permalink": f"https://twitter.com/{username}/status/{post_id}",
            "created_at": post_datetime.strftime('%Y-%m-%dT%H:%M:%S.000Z'),
            "timestamp": timestamp_ms,

            # Author / user info
            "username": username,
            "user_id": user_id,
            "display_name": display_name,
            "profile_pic_url": f"https://pbs.twimg.com/profile_images/{user_id}.jpg",
            "verified": random.random() < 0.5,
            "blue_verified": random.random() < 0.3,
            "followers_count": random.randint(100, 5000000),

            # Content
            "text": text,
            "raw_content": text,
            "language": random.choice(languages),

            # Media / attachments
            "media": media,
            "has_media": has_media,

            # Engagement (Left empty/zero for now as requested)
            "likes": 0,
            "retweets": 0,
            "replies_count": 0,
            "quotes_count": 0,
            "bookmarks": 0,
            "views": 0,

            # Extra metadata
            "source": random.choice(sources),
            "hashtags": hashtags,
            "mentions": [],
            "urls": urls,
            "location": None,
            "lang_code": "en",
            "possibly_sensitive": False,

            # Unused rich objects for now
            "entities": {},
            "card": None
        }
        
        posts.append(post)
    
    # Save to JSON file
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(posts, f, indent=4)
        
    print(f"Successfully generated {num_records} records to '{output_file}'")
    
if __name__ == "__main__":
    generate_advanced_posts()
