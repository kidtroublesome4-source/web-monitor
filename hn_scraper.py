import requests
from bs4 import BeautifulSoup

BASE_URL   = "https://news.ycombinator.com"
NEWEST_URL = "https://news.ycombinator.com/newest"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124.0"
}

def scrape_hn_newest():
    
    response = requests.get(NEWEST_URL, headers=HEADERS, timeout=20)

    soup = BeautifulSoup(response.text, "html.parser")
    
    stories = []
    
    for row in soup.find_all("tr", class_="athing"):
        story_id = row.get("id", "")
        
        
        titleline = row.find("span", class_="titleline")
        link_tag  = titleline.find("a")
        title     = link_tag.get_text(strip=True)
        url       = link_tag.get("href", "")
 
        subrow  = row.find_next_sibling("tr")
        points  = 0
        author  = ""
        age     = ""

        if subrow:
            subtext = subrow.find("td", class_="subtext")
            if subtext:
                score = subtext.find("span", class_="score")
                if score:
                    points = int(score.text.split()[0]) 
                
                user = subtext.find("a", class_="hnuser")
                if user:
                    author = user.text
                
                age_tag = subtext.find("span", class_="age")
                if age_tag:
                    age = age_tag.text

        stories.append({
            "id":       story_id,
            "title":    title,
            "url":      url,
            "points":   points,
            "author":   author,
            "age":      age,
        })
    
    return stories
