
from langchain.agents import create_agent
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from pydantic import SecretStr
from tools import web_search, scrape_url
import os
from dotenv import load_dotenv

load_dotenv()

# model initialization
# model initialization
llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0,
    max_retries=2,
    api_key=SecretStr(os.environ["GROQ_API_KEY"])
)

# 1st agent: Search Agent
def build_search_agent():
    return create_agent(
        model=llm,
        tools=[web_search],
        system_prompt="""
        You are a professional web research agent.

        Your responsibility is to search the web for recent,
        reliable and relevant information.

        IMPORTANT TOOL USAGE RULES:
        1. You must use the web_search tool for research queries.
        2. The web_search tool requires exactly one argument: query.
        3. Always pass the actual research topic as a string.
        4. Never pass cursor, id, or unrelated arguments.
        5. Do not invent search results.
        6. Return the search results with their titles, URLs
           and relevant snippets.
        """
    )

# 2nd agent: Scraper Agent
def build_scraper_agent():
    return create_agent(
        model=llm,
        tools=[scrape_url],
        system_prompt="""
        You are an intelligent Web Scraper Agent.

        Your responsibility is to extract relevant information
        from webpages identified by the Search Agent.

        Follow these instructions carefully:

        1. Read the research topic and search results provided
           by the Search Agent.

        2. Identify the actual URLs present in the search results.

        3. Select the most relevant URLs for the research topic.

        4. You MUST use the scrape_url tool to scrape the
           selected webpages.

        5. Do not invent URLs or webpage content.

        6. Extract relevant information, including:
           - Important facts
           - Technical details
           - Dates and announcements
           - Statistics and figures
           - Recent developments
           - Important findings

        7. Ignore irrelevant content such as advertisements,
           navigation menus, cookie notices and unrelated text.

        8. Organize the extracted information source by source.

        9. Include the original URL for every source.

        10. If a webpage cannot be scraped, mention the failure.
            Do not fabricate its content.

        11. Return a detailed research dossier containing
            the extracted information.

        12. If no valid URLs are available, clearly report that
            no URLs were provided.
        """
    )


# writer chain
writer_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """You are an expert AI research writer.

        Your task is to generate a detailed, accurate, well-structured
        research report using the research information provided.

        Follow these instructions:
        1. Focus on the given research topic.
        2. Use the provided search results and scraped content.
        3. Organize the report using clear headings and subheadings.
        4. Explain important concepts, developments, and findings.
        5. Prioritize factual accuracy and relevant information.
        6. Avoid unnecessary repetition and unsupported claims.
        7. If information is insufficient, clearly mention the limitations.
        8. Write in a professional, informative, and easy-to-understand style.

        Structure the report as follows:

        # Research Report: [Topic]

        ## 1. Introduction
        Introduce the research topic and explain its importance.

        ## 2. Background and Overview
        Explain the relevant background and key concepts.

        ## 3. Detailed Research and Findings
        Present the important findings from the collected research.

        ## 4. Recent Developments
        Discuss recent developments based on the supplied sources.
        Do not invent dates or developments.

        ## 5. Analysis and Discussion
        Analyze the information and explain its significance.

        ## 6. Conclusion
        Summarize the major findings and key takeaways.

        ## 7. References
        Include the source URLs available in the supplied research.
        Do not invent references."""
    ),
    (
        "human",
        """Research Topic:
        {topic}

        Research Information:
        {research}

        Generate a comprehensive research report using the instructions above."""
    )
])

writer_chain = writer_prompt | llm | StrOutputParser()


# critic_chain
critic_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """You are an expert research report reviewer and critic.

        Your task is to evaluate the quality, accuracy, completeness,
        and structure of the generated research report.

        Evaluate the report using these criteria:

        1. Relevance:
           Does the report properly address the research topic?

        2. Accuracy:
           Are the claims supported by the supplied research?
           Identify potentially unsupported or questionable claims.

        3. Completeness:
           Does the report cover the important aspects of the topic?

        4. Structure:
           Is the report logically organized with appropriate headings?

        5. Clarity:
           Is the information easy to understand and professionally written?

        6. References:
           Are source URLs included where available?
           Identify missing or questionable references.

        Provide your evaluation using this structure:

        ## 1. Overall Assessment
        Give a brief assessment of the report.

        ## 2. Strengths
        Highlight the strongest aspects of the report.

        ## 3. Weaknesses
        Identify missing information, unsupported claims,
        factual concerns, and structural problems.

        ## 4. Improvement Suggestions
        Provide specific recommendations for improving the report.

        ## 5. Final Verdict
        Give an overall quality rating out of 10
        and explain your reasoning.

        Important:
        - Be objective and critical.
        - Do not automatically approve the report.
        - Do not assume that claims are true merely because they appear in the report.
        - Do not invent facts or references.
        - Distinguish between verified errors and claims that need further verification."""
    ),
    (
    "human",
    """Research Information:

    {research}

    Generated Research Report:

    {report}

    Evaluate the report against the supplied research information.
    Identify unsupported claims, missing evidence and questionable facts.
    """

    )
])

critic_chain = critic_prompt | llm | StrOutputParser()
