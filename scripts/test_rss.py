"""Test RSS feeds without database dependency."""

import feedparser
import json
from datetime import datetime
from pathlib import Path


def test_rss_feeds():
    """Test RSS feeds and display results."""
    print("🔍 Testing RSS Feeds...")
    print("=" * 50)
    
    # RSS sources to test
    rss_sources = [
        {
            "name": "BBC World",
            "url": "http://feeds.bbci.co.uk/news/world/rss.xml",
            "keywords": ["war", "tension", "protest", "riot", "unrest", "clashes"]
        },
        {
            "name": "Reuters World", 
            "url": "https://www.reuters.com/world/rss",
            "keywords": ["war", "tension", "protest", "riot", "unrest", "clashes"]
        },
        {
            "name": "Al Jazeera",
            "url": "https://www.aljazeera.com/xml/rss/all.xml",
            "keywords": ["war", "tension", "protest", "riot", "unrest", "clashes"]
        },
        {
            "name": "AP News",
            "url": "https://apnews.com/hub/world-news?outputType=rss",
            "keywords": ["war", "tension", "protest", "riot", "unrest", "clashes"]
        }
    ]
    
    all_articles = []
    
    for source in rss_sources:
        print(f"\n📡 Testing {source['name']}...")
        print(f"URL: {source['url']}")
        
        try:
            # Parse RSS feed
            feed = feedparser.parse(source['url'])
            
            if feed.bozo:
                print(f"⚠️  Warning: RSS parsing issues detected")
            
            if not feed.entries:
                print(f"❌ No articles found")
                continue
                
            print(f"✅ Found {len(feed.entries)} articles")
            
            # Filter articles by keywords
            matching_articles = []
            for entry in feed.entries[:10]:  # Check first 10 articles
                title = entry.get('title', '')
                summary = entry.get('summary', '') or entry.get('description', '')
                link = entry.get('link', '')
                published = entry.get('published', '') or entry.get('updated', '')
                
                # Check for keyword matches
                text_to_check = (title + " " + summary).lower()
                matches = [kw for kw in source['keywords'] if kw.lower() in text_to_check]
                
                if matches:
                    article = {
                        'source': source['name'],
                        'title': title,
                        'summary': summary[:200] + "..." if len(summary) > 200 else summary,
                        'link': link,
                        'published': published,
                        'matched_keywords': matches
                    }
                    matching_articles.append(article)
                    all_articles.append(article)
            
            print(f"🎯 Found {len(matching_articles)} articles matching keywords")
            
            # Display matching articles
            for i, article in enumerate(matching_articles[:3], 1):
                print(f"  {i}. {article['title'][:80]}...")
                print(f"     Keywords: {', '.join(article['matched_keywords'])}")
                print(f"     Link: {article['link']}")
                print()
                
        except Exception as e:
            print(f"❌ Error testing {source['name']}: {e}")
    
    # Save results to file
    if all_articles:
        results_file = Path("rss_test_results.json")
        with open(results_file, "w", encoding="utf-8") as f:
            json.dump(all_articles, f, indent=2, ensure_ascii=False, default=str)
        print(f"💾 Results saved to: {results_file}")
    
    print("=" * 50)
    print(f"✅ RSS Test completed! Found {len(all_articles)} matching articles total")


def test_single_rss(url: str, keywords: list = None):
    """Test a single RSS feed."""
    if keywords is None:
        keywords = ["war", "tension", "protest", "riot", "unrest", "clashes"]
    
    print(f"🔍 Testing RSS Feed: {url}")
    print("=" * 50)
    
    try:
        feed = feedparser.parse(url)
        
        if feed.bozo:
            print("⚠️  Warning: RSS parsing issues detected")
        
        if not feed.entries:
            print("❌ No articles found")
            return
        
        print(f"✅ Found {len(feed.entries)} articles")
        
        # Show first 5 articles
        for i, entry in enumerate(feed.entries[:5], 1):
            title = entry.get('title', 'No title')
            summary = entry.get('summary', '') or entry.get('description', '')
            link = entry.get('link', '')
            published = entry.get('published', '') or entry.get('updated', '')
            
            print(f"\n{i}. {title}")
            print(f"   Published: {published}")
            print(f"   Summary: {summary[:100]}...")
            print(f"   Link: {link}")
            
            # Check keywords
            text_to_check = (title + " " + summary).lower()
            matches = [kw for kw in keywords if kw.lower() in text_to_check]
            if matches:
                print(f"   🎯 Matches: {', '.join(matches)}")
            else:
                print(f"   ❌ No keyword matches")
                
    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        # Test specific RSS feed
        url = sys.argv[1]
        keywords = sys.argv[2].split(',') if len(sys.argv) > 2 else None
        test_single_rss(url, keywords)
    else:
        # Test all RSS feeds
        test_rss_feeds()
