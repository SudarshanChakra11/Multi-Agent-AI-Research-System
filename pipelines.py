
import re

from agents import (
    build_search_agent,
    build_scraper_agent,
    writer_chain,
    critic_chain
)


def run_research_pipeline(topic: str) -> dict:

    state = {}

    # ==========================================
    # STEP 1: SEARCH AGENT
    # ==========================================

    print("\n" + "=" * 50)
    print("STEP 1 - SEARCH AGENT")
    print("=" * 50)

    search_agent = build_search_agent()

    search_result = search_agent.invoke({
        "messages": [
            ("user",
             f"Find recent, reliable and detailed information about: {topic}")
        ]
    }) #type: ignore

    search_messages = search_result["messages"]

    # Get the final Search Agent response
    search_response = str(search_messages[-1].content)

    # Also retain the actual web_search tool output.
    # This helps preserve URLs even if the LLM omits them.
    search_tool_outputs = [
        str(message.content)
        for message in search_messages
        if getattr(message, "name", None) == "web_search"
    ]

    state["search_results"] = (
        search_response
        + "\n\nRAW SEARCH TOOL RESULTS:\n"
        + "\n\n".join(search_tool_outputs)
    )

    print("\nSearch Results:\n")
    print(state["search_results"][:500])

    # ==========================================
    # STEP 2: EXTRACT URLS
    # ==========================================

    print("\n" + "=" * 50)
    print("STEP 2 - IDENTIFY SOURCE URLS")
    print("=" * 50)

    urls = re.findall(
        r"URL:\s*(https?://[^\s]+)",
        state["search_results"]
    )

    # Remove trailing punctuation and duplicate URLs
    urls = list(dict.fromkeys(
        url.rstrip(".,;)")
        for url in urls
    ))

    if not urls:
        raise ValueError(
            "No valid URLs were found in the Search Agent results. "
            "The Scraper Agent cannot continue."
        )

    print(f"\nFound {len(urls)} URLs:")

    for url in urls:
        print(url)

    # ==========================================
    # STEP 3: SCRAPER AGENT
    # ==========================================

    print("\n" + "=" * 50)
    print("STEP 3 - SCRAPER AGENT")
    print("=" * 50)

    scraper_agent = build_scraper_agent()

    scraper_input = f"""
    Research Topic:
    {topic}

    Search Results:
    {state["search_results"]}

    URLs that must be scraped:
    {chr(10).join(urls)}

    Instructions:
    Use the scrape_url tool for EVERY URL listed above.
    Analyze the extracted content and prepare a detailed
    research dossier relevant to the research topic.
    """

    scraper_result = scraper_agent.invoke({
        "messages": [
            ("user", scraper_input)
        ]
    }) #type: ignore

    scraper_messages = scraper_result["messages"]

    # Collect actual output returned by BeautifulSoup scraper
    scraped_tool_outputs = [
        str(message.content)
        for message in scraper_messages
        if getattr(message, "name", None) == "scrape_url"
    ]

    if not scraped_tool_outputs:
        raise RuntimeError(
            "Scraper Agent did not invoke scrape_url. "
            "Writer Chain execution stopped."
        )

    # Keep only successful scraping results
    successful_scrapes = [
        content
        for content in scraped_tool_outputs
        if content.strip()
        and "Failed to scrape" not in content
        and "Unexpected scraping error" not in content
    ]

    if not successful_scrapes:
        raise RuntimeError(
            "All webpage scraping attempts failed. "
            "Writer Chain execution stopped."
        )

    state["scraped_content"] = "\n\n".join(successful_scrapes)

    # Also retain the Scraper Agent's analysis
    state["scraper_analysis"] = str(scraper_messages[-1].content)

    print("\nSuccessfully scraped webpages:",
          len(successful_scrapes))

    print("\nScraped Content:\n")
    print(state["scraped_content"][:500])

    # ==========================================
    # STEP 4: WRITER CHAIN
    # ==========================================

    print("\n" + "=" * 50)
    print("STEP 4 - WRITER CHAIN")
    print("=" * 50)

    research_combined = f"""
    SEARCH RESULTS:
    {state["search_results"]}

    ACTUAL SCRAPED WEBPAGE CONTENT:
    {state["scraped_content"]}

    SCRAPER AGENT ANALYSIS:
    {state["scraper_analysis"]}
    """

    state["research_information"] = research_combined

    state["report"] = writer_chain.invoke({
        "topic": topic,
        "research": research_combined
    })

    print("\nFinal Research Report:\n")
    print(state["report"])

    # ==========================================
    # STEP 5: CRITIC CHAIN
    # ==========================================

    print("\n" + "=" * 50)
    print("STEP 5 - CRITIC CHAIN")
    print("=" * 50)

    state["feedback"] = critic_chain.invoke({
    "report": state["report"],
    "research": state["research_information"]
})

    print("\nCritic Feedback:\n")
    print(state["feedback"])

    return state


if __name__ == "__main__":

    topic = input("Enter a research topic: ")

    run_research_pipeline(topic)


#Problems Faced: Token Limits were hitting all the time during the execution of the projects
#Many times I reduced the content size to 500 characters from 3000 characters to avoid hitting the token limit.