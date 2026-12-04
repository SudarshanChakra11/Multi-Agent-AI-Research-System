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
    results = tavily.search(query=query, max_results=2)
    out = []
    for result in results['results']:
        out.append(f"Title: {result['title']}\nURL: {result['url']}\nSnippet: {result['content'][:300]}")
    return "\n----\n".join(out)



@tool
def scrape_url(url: str) -> str:
    """
    Scrape a webpage using BeautifulSoup and return its
    readable text content for detailed research.
    """
    try:
        response = requests.get(
            url,
            timeout=20,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36"
            }
        )

        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        # Remove unnecessary HTML elements
        for tag in soup([
            "script", "style", "nav", "footer",
            "header", "aside", "form", "iframe"
        ]):
            tag.decompose()

        # Extract readable webpage content
        page_title = soup.title.get_text(strip=True) if soup.title else "No title"

        content = soup.get_text(separator=" ", strip=True)

        # Limit content to avoid excessively large LLM inputs
        content = content[:500]

        return (
            f"Source URL: {url}\n"
            f"Page Title: {page_title}\n\n"
            f"Extracted Content:\n{content}"
        )

    except requests.exceptions.RequestException as e:
        return f"Failed to scrape {url}: {str(e)}"

    except Exception as e:
        return f"Unexpected scraping error for {url}: {str(e)}"
