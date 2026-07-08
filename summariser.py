"""
summariser.py
Summarises each article using Groq API (Llama 3.3 70B).
Free — 14,400 requests/day.
"""
 
import os
from groq import Groq
 
client = Groq(api_key=os.environ.get("GROQ_API_KEY", ""))
 
PROMPT = """Summarise this news article in exactly 1 sentence.
Maximum 25 words.
Be specific about the key fact or development.
Do not start with the words The or This.
 
Title: {title}
Content: {content}
 
One sentence summary:"""
 
 
def summarise_article(article: dict) -> dict:
    try:
        response = client.chat.completions.create(
            model    = "llama-3.3-70b-versatile",
            messages = [
                {
                    "role":    "user",
                    "content": PROMPT.format(
                        title   = article["title"],
                        content = article["summary"][:500]
                    )
                }
            ],
            max_tokens = 100,
        )
        result = response.choices[0].message.content.strip()
        words  = result.split()
        if len(words) > 35:
            article["ai_summary"] = " ".join(words[:25]) + "."
        else:
            article["ai_summary"] = result
 
    except Exception as e:
        print(f"   Warning: {e}")
        article["ai_summary"] = article["summary"][:150]
 
    return article
 
 
def summarise_articles(articles: list) -> list:
    total = len(articles)
    print(f"   Summarising {total} articles with Llama 3.3 70B...")
    result = []
    for i, article in enumerate(articles, 1):
        print(f"   [{i}/{total}] {article['title'][:55]}...")
        result.append(summarise_article(article))
    print("   Summarisation complete")
    return result