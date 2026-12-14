import streamlit as sl
from asyncio import run
from typing import TypedDict, Literal, cast
from uuid import uuid4
from geoagent.core.agent import GeoAgent

sl.set_page_config("GeoAgent", page_icon="🌍", layout="centered")

sl.title("GeoAgent")
sl.caption("Ask questions about Earth observations and disaster monitoring.")


@sl.cache_resource
def get_agent():
    return GeoAgent()


agent = get_agent()


class Message(TypedDict):
    role: Literal["user", "assistant"]
    content: str


if "tid" not in sl.session_state:
    sl.session_state.tid = str(uuid4())

if "messages" not in sl.session_state:
    sl.session_state.messages = []

messages = cast(list[Message], sl.session_state["messages"])

for message in messages:
    with sl.chat_message(message["role"]):
        sl.markdown(message["content"])

question = sl.chat_input("Type your query...")

if question:
    messages.append(
        {
            "role": "user",
            "content": question,
        }
    )

    with sl.chat_message("user"):
        sl.markdown(question)

    with sl.chat_message("assistant"):
        with sl.spinner("Munching..."):
            try:
                result = run(agent.ask(question=question, id=sl.session_state.tid))

                answer = result["messages"][-1]
                sl.markdown(answer.text)
            except Exception as e:
                sl.error(f"Agent error: {e}")
                sl.stop()

    messages.append(
        {
            "role": "assistant",
            "content": answer.text,
        }
    )
