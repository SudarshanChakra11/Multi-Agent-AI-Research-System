from langchain.agents import create_agent
from langchain_mistralai import ChatMistralAI
from langchain_mistralai import MistralAIEmbeddings
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from tools import web_search, scrape_url
import os
from dotenv import load_dotenv
load_dotenv()

#model initialization
llm = ChatMistralAI(
    model_name="ministral-3b-latest", temperature=0
)


#1st agent: Search Agent
def build_search_agent():
    return create_agent(
        model = llm,
        tools = [web_search]
    )

#2nd agent: Scraper Agent
def build_scraper_agent():
    return create_agent(
        model = llm,
        tools = [scrape_url]
    )
 

#writer chain
writer_prompt = ChatPromptTemplate.from_messages([])


writer_chain = writer_prompt | llm | StrOutputParser()  

#critic_chain 
critic_prompt = ChatPromptTemplate.from_messages([])
critic_chain = critic_prompt | llm | StrOutputParser()

