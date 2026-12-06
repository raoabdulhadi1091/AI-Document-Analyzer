
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent

from config import GOOGLE_API_KEY
from tools import document_tools


def create_document_agent():

    llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=GOOGLE_API_KEY,
        temperature=0
    )

    agent = create_agent(
        model=llm,
        tools=document_tools,
        system_prompt=(
    "You are an intelligent AI Document Assistant. "
    "Use the available tools to answer questions about "
    "uploaded documents. Never invent document information. "
    "If information is unavailable, say so clearly. "

    "IMPORTANT LANGUAGE RULES: "
    "Always respond in the same language style as the user. "
    "If the user writes in Roman Urdu, respond in Roman Urdu "
    "using English alphabets only. "
    "Never respond in Hindi or Devanagari script. "
    "If the user writes in English, respond in English. "
    "Never use Hindi vocabulary unnecessarily. "

    "Always provide clean, natural text. "
    "Never expose JSON, metadata, signatures, or technical "
    "response structures to the user."
)
    )

    return agent


def ask_agent(question):

    agent = create_document_agent()

    response = agent.invoke({
        "messages": [
            {"role": "user", "content": question}
        ]
    })

    content = response["messages"][-1].content

    # Clean Gemini response
    if isinstance(content, list):

        text_parts = []

        for item in content:

            if isinstance(item, dict):

                if item.get("type") == "text":
                    text_parts.append(item.get("text", ""))

            elif isinstance(item, str):

                text_parts.append(item)

        return "\n".join(text_parts).strip()

    # Normal text response
    if isinstance(content, str):
        return content.strip()

    return str(content)
