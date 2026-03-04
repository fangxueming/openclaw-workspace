import requests
from bs4 import BeautifulSoup
import json
from datetime import datetime

# Fetch news from Yicai
url = "https://www.yicai.com/news/"
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}

try:
    response = requests.get(url, headers=headers, timeout=10)
    response.encoding = 'utf-8'
    soup = BeautifulSoup(response.text, 'html.parser')
    
    # Extract news items - look for links with /news/ in href
    news_items = []
    for a in soup.find_all('a', href=True):
        href = a['href']
        if '/news/1030' in href and a.get_text(strip=True):
            title = a.get_text(strip=True)
            if title and len(title) > 10:
                news_items.append(title)
                if len(news_items) >= 10:
                    break
    
    # Save to file
    output = {
        'time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'news': news_items
    }
    
    with open(r'C:\Users\18757\.openclaw\workspace\news_update.json', 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    
    print(f"News fetched: {len(news_items)} items")
    
except Exception as e:
    print(f"Error: {e}")
