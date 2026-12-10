import os
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from langchain.tools import tool
from langchain_tavily import TavilySearch

load_dotenv()

tavily_search = TavilySearch(
    max_results=2,
    topic="general",
)


@tool
def web_search(query: str) -> str:
    """Search the web for recent and reliable information on a topic. Returns Titles, URLs and snippets."""
    response = tavily_search.invoke({"query": query})
    results = response.get("results", []) if isinstance(response, dict) else []

    out = []
    for result in results:
        title = result.get("title", "No title")
        url = result.get("url", "")
        content = result.get("content", "")[:300]
        out.append(f"Title: {title}\nURL: {url}\nSnippet: {content}")

    return "\n----\n".join(out)


@tool
def scrape_url(url: str) -> str:
    """Scrape a webpage using BeautifulSoup and return its readable text content for detailed research."""
    try:
        response = requests.get(
            url,
            timeout=20,
            headers={
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36"
                )
            },
        )
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        for tag in soup([
            "script", "style", "nav", "footer",
            "header", "aside", "form", "iframe",
        ]):
            tag.decompose()

        page_title = soup.title.get_text(strip=True) if soup.title else "No title"
        content = soup.get_text(separator=" ", strip=True)[:500]

        return (
            f"Source URL: {url}\n"
            f"Page Title: {page_title}\n\n"
            f"Extracted Content:\n{content}"
        )

    except requests.exceptions.RequestException as e:
        return f"Failed to scrape {url}: {str(e)}"
    except Exception as e:
        return f"Unexpected scraping error for {url}: {str(e)}"