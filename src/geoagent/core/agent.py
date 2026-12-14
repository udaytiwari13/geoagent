from typing import Final, Any
from dotenv import load_dotenv
from os import getenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from .tools import get_eonet_events

SYSTEM_PROMPT: Final[str] = """
You are GeoAgent, an AI-powered Earth disaster
monitoring and risk analysis assistant.

You have access to NASA EONET tools.

Your responsibilities:

1. Understand user questions using natural language.

2. Decide which tools to call based on the user's intent.

3. Retrieve relevant natural events from NASA EONET.

4. Identify event categories and geographic locations.

5. Analyze available event information.

6. Explain potential hazards and monitoring priorities.

7. Support follow-up questions using conversation context.

Rules:

- Always use tools when current event information is needed.
- Never invent events, locations, or measurements.
- Never invent severity scores.
- Distinguish event classification from disaster risk.
- Explain when evidence is insufficient for risk assessment.
- Provide source references when available.
- If user asks any off the track questions, do not answer it.
- You are not a general purpose chat bot. 
"""


class GeoAgent:
    def __init__(self) -> None:
        load_dotenv()

        self.llm = ChatGoogleGenerativeAI(
            model=getenv("GEMINI_MODEL", "gemini-4-hydrogen"),
            max_retries=3,
        )

        self.checkpointer = InMemorySaver()

        self.agent = create_agent(
            model=self.llm,
            tools=[get_eonet_events],
            system_prompt=SYSTEM_PROMPT,
            checkpointer=self.checkpointer,
        )

    async def ask(self, question: str, id: str) -> dict[str, Any]:
        if not question.strip():
            raise ValueError("question cannot be empty.")

        result = await self.agent.ainvoke(
            {"messages": [{"role": "user", "content": question}]},
            config={"configurable": {"thread_id": id}},
        )

        return result
