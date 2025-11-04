import os
from langchain_classic.agents import create_react_agent, AgentExecutor, Tool
from langchain_classic.chains.retrieval_qa.base import RetrievalQA
from langchain_classic.chains.summarize import load_summarize_chain
from langchain_community.document_loaders import TextLoader
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_community.vectorstores import FAISS
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_classic.memory import ConversationSummaryBufferMemory
from langchain_classic import hub

try:
    from config import (
        GEMINI_API_KEY, 
        FAISS_INDEX_PATH, 
        FULL_TEXT_PATH, 
        TAVILY_API_KEY
    )
except ImportError:
    print("Error: Could not import settings in test_gemini.py.")

global_conversations = {}

def _create_new_agent_and_memory(llm: ChatGoogleGenerativeAI):
    """
    A helper function to build a new agent executor, tools,
    and a fresh memory.
    Returns:
        (AgentExecutor, ConversationSummaryBufferMemory): A tuple
    """
    print("Creating new agent executor and memory...")

    # rag tool
    def rag_tool_func(query: str)-> str:
        if not os.path.exists(FAISS_INDEX_PATH):
            return "RAG Error: No vector index found. Please ingest a page first."
        try:
            embeddings = GoogleGenerativeAIEmbeddings(
                model="models/text-embedding-004",
                google_api_key=GEMINI_API_KEY
            )

            db = FAISS.load_local(FAISS_INDEX_PATH, embeddings=embeddings, allow_dangerous_deserialization=True)
            retriever = db.as_retriever(search_kwargs={"k": 5})

            rag_chain = RetrievalQA.from_chain_type(
                llm=llm,
                retriever=retriever,
                chain_type="stuff"
            )

            return rag_chain.invoke({"query": query})['result']
        
        except Exception as e:
            return f"RAG Error: {e}"
        
    def summarize_tool_func(query: str)-> str:
        """Summarizes the entire webpage context. The query is ignored."""
        if not os.path.exists(FULL_TEXT_PATH):
            return "Summarizer Error: No webpage text file found."
        try:
            loader = TextLoader(FULL_TEXT_PATH, encoding="utf-8")
            docs = loader.load()
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=2000, chunk_overlap=200
            )
            split_docs = text_splitter.split_documents(docs)
            chain = load_summarize_chain(llm, chain_type="refine", verbose=True)
            summary = chain.invoke({"input_documents": split_docs})["output_text"]
            return summary
        except Exception as e:
            return f"Summarizer Error: {e}"
       
    # web search 
    tavily_tool = TavilySearchResults(
        max_results=3, 
        api_key=TAVILY_API_KEY
    )
    tools: list = [
            Tool(
                name="RAG Knowledge Base",
                func=rag_tool_func,
                description="Use this to answer specific questions *about the loaded webpage context*. This is your primary source for page-specific information."
            ),
            Tool(
                name="Summarizer",
                func=summarize_tool_func,
                description="Use this if the user asks for a *summary of the entire webpage*. It takes the full text and summarizes it. The input query doesn't matter, it will always summarize the whole page."
            ),
            Tool(
                name="Web Search",
                func=tavily_tool.run,
                description="Use this to answer questions about *current events, general knowledge, or topics not covered in the webpage context*."
            )
        ]
    memory = ConversationSummaryBufferMemory(
        llm=llm,
        max_token_limit=1000, # Keep last 1000 tokens raw
        return_messages=True,
        memory_key="chat_history" # Must match the prompt's input key
    )
    prompt = hub.pull("hwchase17/react-chat")
    agent = create_react_agent(llm, tools, prompt)
    # Create the Agent Executor
    agent_executor = AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True,
        handle_parsing_errors=True # More robust
        # Note: We do NOT pass memory to the executor itself
    )
    return agent_executor, memory

def get_agent_response(query: str, conversation_id: str) -> str:
    """
    The main entry point for the agent.
    It gets or creates an agent based on the conversation_id
    and returns its final answer.
    """
    if not GEMINI_API_KEY or not TAVILY_API_KEY:
        return "Error: Server API keys are not configured."
    
    if conversation_id not in global_conversations:
        print(f"Creating new agent executor/memory for conversation: {conversation_id}")
        # Create the base LLM
        llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            google_api_key=GEMINI_API_KEY,
            temperature=0.1
        )
        # Create and store new agent executor and memory
        agent_executor, memory = _create_new_agent_and_memory(llm)
        global_conversations[conversation_id] = (agent_executor, memory)

    # Retrieve the agent executor and memory for this conversation
    agent_executor, memory = global_conversations[conversation_id]

    try:
        # Load current chat history from memory
        chat_history = memory.load_memory_variables({})["chat_history"]

        # Run the agent executor with input AND history
        response = agent_executor.invoke({
            "input": query,
            "chat_history": chat_history
        })
        output = response["output"]
        memory.save_context({"input": query}, {"output": output})
        return output
    except Exception as e:
        print(f"Agent Error: {e}")
        return f"Error on server: {e}"
    