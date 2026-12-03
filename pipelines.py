from agents import build_search_agent, build_scraper_agent, writer_chain, critic_chain

def run_research_pipeline(topic : str) -> dict:

    state = {}

    #search agent working

    print("\n "+"="*50)
    print("step 1 - search agent is working...")
    print("="*50)

    search_agent = build_search_agent()
    search_result = search_agent.invoke({"messages" : [("user", f"Find recent, reliable and detailed information about: {topic}")]}) # pyright: ignore[reportArgumentType]

    state["search_results"] = search_result['messages'][-1].content

    print("\n search result", state['search_results'])



    #scraper agent working
    print("\n "+"="*50)
    print("step 2 - scraper agent is working...")
    print("="*50)

    scraper_agent = build_scraper_agent()
    scraper_result = scraper_agent.invoke(
        {"messages" : [("user", f"Based on the search results about: '{topic}', "
                         f"pick the most relevant URL and scrape it for deeper content. \n\n"
                         f"Search Resultd:\n{state['search_results'][:500]}"
                        )]}) # type: ignore

    state["scraped_content"] = scraper_result["messages"][-1].content

    print("\n Scraped Content: \n", state["scraped_content"])


    #writer chain working
    print("\n "+"="*50)
    print("step 3 - writer chain is writing the report...")
    print("="*50)

    research_combined = (
    f"SEARCH_RESULTS: \n {state['search_results']}\n\n"
    f"DETAILED_SCRAPED_CONTENT: \n {state['scraped_content']}")


    state["report"] = writer_chain.invoke({"topic": topic, 
                        "research": research_combined}) # type: ignore 

    print("\n Final Report: \n", state["report"])


    #critic chain working
    print("\n "+"="*50)
    print("step 4 - critic chain is reviewing the report...")
    print("="*50)

    state["feedback"] = critic_chain.invoke({"report": state["report"]}) # type: ignore

    print("\n Feedback: \n", state["feedback"])


    return state

if __name__ == "__main__":
    topic = input("Enter a research topic: ")
    run_research_pipeline(topic)