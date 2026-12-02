from langchain.tools import tool
import requests
from bs4 import BeautifulSoup
from rich.pretty import pprint
from tavily import TavilyClient
import os
from dotenv import load_dotenv
from rich import print
load_dotenv()

tavily = TavilyClient(api_key = os.getenv("TAVILY_API_KEY"))

@tool
def web_search(query: str) -> str:
    """Search the web for recent and reliable information on a topic. Returns Titles, URLs and snippets."""
    results = tavily.search(query = query, max_results = 2)
    out = []
    for result in results['results']:
        out.append(f"Title: {result['title']}\nURL: {result['url']}\nSnippet: {result['content'][:300]}")
    return "\n----\n".join(out)


@tool
def scrape_url(url: str) -> str:
    """Scrape the content of a webpage and return the clean context from a given URL for deeper reading."""
    try: 
        response = requests.get(url, timeout = 8, headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'})
        soup = BeautifulSoup(response.text, 'html.parser')
        # Remove script and style elements
        for tag in soup(["script", "style","nav","footer"]):
            tag.decompose()
        return soup.get_text(separator=' ', strip=True)[:1000]  # Return first 1000 characters of clean text    
    except Exception as e:
        return f"Error scraping the URL: {e}"

print(scrape_url.invoke({
    "url": "https://timesofindia.indiatimes.com/toi-blogs/from-toi-print/jobs-are-growing-in-india-but-where-and-what-kind-matters-too/articleshow/135416034.cms"
}))