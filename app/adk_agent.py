import asyncio
import sys

from google.adk.agents import Agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from app import tools
from app.agent import INSTRUCTIONS, MODEL

# Google ADK でのエージェント定義
root_agent = Agent(
    name="study_assistant",
    model=MODEL,
    instruction=INSTRUCTIONS,
    # pydantic-ai の agent.tool_plain(...) と違い、リストでそのまま渡せる
    tools=[tools.search_materials, tools.make_quiz],
)


async def run_once(question: str) -> None:
    session_service = InMemorySessionService()
    session = await session_service.create_session(
        app_name="study_app", user_id="student"
    )
    runner = Runner(
        agent=root_agent,
        app_name="study_app",
        session_service=session_service,
    )

    content = types.Content(
        role="user",
        parts=[types.Part.from_text(text=question)],
    )

    print(f"[model] {MODEL}")
    async for event in runner.run_async(
        user_id="student", session_id=session.id, new_message=content
    ):
        # ツール呼び出しがあれば表示（--trace の代わり）
        if event.get_function_calls():
            for fc in event.get_function_calls():
                print(f"[tool call]   {fc.name}({fc.args})")
        # 最終回答を表示
        if event.is_final_response() and event.content and event.content.parts:
            print(event.content.parts[0].text)


if __name__ == "__main__":
    question = (
        " ".join(sys.argv[1:])
        if len(sys.argv) > 1
        else "第2回の内容から確認問題を1問出して"
    )
    asyncio.run(run_once(question))