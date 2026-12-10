import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any

from langchain_core.messages import HumanMessage

from agents import (
    build_search_agent,
    build_scraper_agent,
    writer_chain,
    critic_chain,
)
from tools import scrape_url


# --------------------------------------------------
# RESOURCE / TOKEN LIMITS
# --------------------------------------------------

MAX_URLS = 3
MAX_WORKERS = 3

# tools.py currently returns up to 1,000 characters per page.
# Keep this limit here as a second safeguard.
MAX_CHARS_PER_PAGE = 1_000

# Keep the context sent to later LLM stages compact without truncating evidence.
MAX_CRITIC_EVIDENCE_CHARS = 4_500


def run_research_pipeline(
    topic: str,
    on_step=None,
    on_progress=None,
) -> dict[str, Any]:
    """
    Runs the research workflow:

    1. Search Agent
    2. Python URL extraction
    3. Concurrent Python scraping with BeautifulSoup
    4. Scraper Agent content analysis
    5. Writer Chain (streamed progressively)
    6. Critic Chain

    on_step, when provided, receives the current stage number.
    on_progress, when provided, receives partial results as each stage completes.
    """

    def notify(step: int) -> None:
        if on_step is not None:
            on_step(step)

    def emit(partial: dict[str, Any]) -> None:
        if on_progress is not None:
            on_progress(partial)

    state: dict[str, Any] = {}

    # ==========================================
    # STEP 1: SEARCH AGENT
    # ==========================================

    notify(1)

    print("\n" + "=" * 50)
    print("STEP 1 - SEARCH AGENT")
    print("=" * 50)

    search_agent = build_search_agent()

    search_result = search_agent.invoke({
        "messages": [
            HumanMessage(
                content=(
                    "Find recent, reliable and detailed information about: "
                    f"{topic}"
                )
            )
        ]
    })  # type: ignore[arg-type]

    search_messages = search_result["messages"]

    # Keep the agent's final response and the actual search-tool outputs.
    search_response = str(search_messages[-1].content)

    search_tool_outputs = [
        str(message.content)
        for message in search_messages
        if getattr(message, "name", None) == "web_search"
    ]

    raw_search_results = "\n\n".join(search_tool_outputs)

    state["search_results"] = (
        search_response
        + "\n\nRAW SEARCH TOOL RESULTS:\n"
        + raw_search_results
    )

    print("\nSearch completed.")
    print(f"Search result preview:\n{state['search_results'][:500]}")

    # ==========================================
    # STEP 2: EXTRACT SOURCE URLS
    # ==========================================

    notify(2)

    print("\n" + "=" * 50)
    print("STEP 2 - IDENTIFY SOURCE URLS")
    print("=" * 50)

    urls = re.findall(
        r"URL:\s*(https?://[^\s]+)",
        state["search_results"],
    )

    # Remove trailing punctuation and duplicate URLs, preserving order.
    urls = list(dict.fromkeys(
        url.rstrip(".,;)")
        for url in urls
    ))

    if not urls:
        raise ValueError(
            "No URLs were found in the Search Agent results. "
            "Check the web_search tool output and URL format."
        )

    # Limit the number of pages to control scraping time and LLM context size.
    selected_urls = urls[:MAX_URLS]

    print(f"URLs found: {len(urls)}")
    print(f"URLs selected for scraping: {len(selected_urls)}")

    for url in selected_urls:
        print(url)

    # Emit search results immediately so Sources tab displays while scraping runs
    emit({
        "search_results": state["search_results"],
        "scraper_analysis": "_Scraping and analyzing sources..._",
        "report": "_Waiting for Scraper Agent to finish before generating report..._",
        "feedback": "_Waiting for report generation..._",
    })

    # ==========================================
    # STEP 3: PYTHON SCRAPING + SCRAPER ANALYSIS
    # ==========================================

    notify(3)

    print("\n" + "=" * 50)
    print("STEP 3 - PYTHON SCRAPING")
    print("=" * 50)

    print(
        f"Starting concurrent BeautifulSoup scraping "
        f"for {len(selected_urls)} URLs..."
    )

    def scrape_single_url(url: str) -> tuple[str, str, bool]:
        """Run the existing LangChain BeautifulSoup tool for one URL."""
        try:
            result = scrape_url.invoke({"url": url})
            content = str(result).strip()

            if (
                not content
                or content.startswith("Error scraping")
                or "Error scraping the URL:" in content
            ):
                return url, content or "Empty page content", False

            # Apply a per-page cap even if tools.py later returns more text.
            return url, content[:MAX_CHARS_PER_PAGE], True

        except Exception as exc:
            return url, f"Error scraping the URL: {exc}", False

    scrape_results: dict[str, tuple[str, bool]] = {}

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        future_to_url = {
            executor.submit(scrape_single_url, url): url
            for url in selected_urls
        }

        for future in as_completed(future_to_url):
            url = future_to_url[future]

            try:
                result_url, content, success = future.result()
            except Exception as exc:
                result_url, content, success = (
                    url,
                    f"Error scraping the URL: {exc}",
                    False,
                )

            scrape_results[result_url] = (content, success)

            if success:
                print(f"[SUCCESS] {result_url}")
            else:
                print(f"[FAILED] {result_url} - {content[:150]}")

    # Reassemble in original search order rather than completion order.
    successful_sources: list[str] = []
    failed_urls: list[str] = []

    for url in selected_urls:
        content, success = scrape_results[url]

        if success:
            successful_sources.append(
                f"Source URL: {url}\nContent: {content}"
            )
        else:
            failed_urls.append(url)

    if not successful_sources:
        raise RuntimeError(
            "All webpage scraping attempts failed. "
            "The Writer Chain cannot continue without source content."
        )

    state["scraped_content"] = "\n\n".join(successful_sources)

    state["scraping_summary"] = {
        "total_urls_found": len(urls),
        "urls_selected": len(selected_urls),
        "successful_urls": len(successful_sources),
        "failed_urls": failed_urls,
    }

    print("\nScraping Summary")
    print("-" * 40)
    print(f"URLs found: {len(urls)}")
    print(f"URLs selected: {len(selected_urls)}")
    print(f"Successfully scraped: {len(successful_sources)}")
    print(f"Failed: {len(failed_urls)}")

    # ------------------------------------------
    # Scraper Agent: analyze the scraped content
    # ------------------------------------------

    print("\nAnalyzing scraped content with Scraper Agent...")

    scraper_agent = build_scraper_agent()

    scraper_input = f"""
Research topic:
{topic}

Scraped source content:
{state["scraped_content"]}

Analyze the supplied sources. Extract the most relevant facts,
dates, figures, developments and technical details. Organize the
findings by source. Do not add facts that are not present in the
supplied content. Mention gaps or conflicting information.
Keep the analysis concise and evidence-based.
"""

    scraper_result = scraper_agent.invoke({
        "messages": [HumanMessage(content=scraper_input)]
    })  # type: ignore[arg-type]

    scraper_messages = scraper_result["messages"]
    state["scraper_analysis"] = str(scraper_messages[-1].content)

    print("\nScraper Agent analysis completed.")
    print(f"Analysis preview:\n{state['scraper_analysis'][:500]}")

    # Emit scraper analysis immediately while Writer Chain begins
    emit({
        "search_results": state["search_results"],
        "scraper_analysis": state["scraper_analysis"],
        "report": "_Generating structured research report..._",
        "feedback": "_Waiting for report generation..._",
    })

    # ==========================================
    # STEP 4: WRITER CHAIN
    # ==========================================

    notify(4)

    print("\n" + "=" * 50)
    print("STEP 4 - WRITER CHAIN")
    print("=" * 50)

    # Give the Writer the analysis and source references, not the full
    # scraped pages again. This avoids repeating large context.
    source_references = "\n".join(
        f"- {url}" for url in selected_urls
    )

    research_for_writer = f"""
SCRAPER AGENT ANALYSIS:
{state["scraper_analysis"]}

SOURCE URLS:
{source_references}

SCRAPING SUMMARY:
{state["scraping_summary"]}
"""

    state["research_information"] = research_for_writer

    report_chunks: list[str] = []
    for i, chunk in enumerate(
        writer_chain.stream({"topic": topic, "research": research_for_writer})
    ):
        report_chunks.append(chunk)
        if i % 12 == 0:
            emit({
                "search_results": state["search_results"],
                "scraper_analysis": state["scraper_analysis"],
                "report": "".join(report_chunks),
                "feedback": "_Evaluating report with Critic Chain..._",
            })

    state["report"] = "".join(report_chunks)

    # Emit completed report immediately while Critic Chain evaluates
    emit({
        "search_results": state["search_results"],
        "scraper_analysis": state["scraper_analysis"],
        "report": state["report"],
        "feedback": "_Evaluating report with Critic Chain..._",
    })

    print("\nFinal Research Report:")
    print(state["report"])

    # ==========================================
    # STEP 5: CRITIC CHAIN
    # ==========================================

    notify(5)

    print("\n" + "=" * 50)
    print("STEP 5 - CRITIC CHAIN")
    print("=" * 50)

    # Keep critic evidence bounded. The critic receives the report and
    # concise analysis, rather than all original page text.
    critic_evidence = research_for_writer[:MAX_CRITIC_EVIDENCE_CHARS]

    state["feedback"] = critic_chain.invoke({
        "report": state["report"],
        "research": critic_evidence,
    })

    print("\nCritic Feedback:")
    print(state["feedback"])

    return state


if __name__ == "__main__":
    research_topic = input("Enter a research topic: ").strip()

    if not research_topic:
        raise ValueError("Research topic cannot be empty.")

    run_research_pipeline(research_topic)