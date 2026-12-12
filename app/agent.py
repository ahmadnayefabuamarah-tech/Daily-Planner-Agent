import os
from typing import Annotated, TypedDict
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage, BaseMessage
from langgraph.graph import StateGraph, START
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.memory import MemorySaver
from .tools import ALL_TOOLS

load_dotenv()

SYSTEM_PROMPT = """
أنت مساعد ذكي لإدارة وتخطيط المهام اليومية (Daily Planner AI Agent) مبني بهندسة LangGraph.
تتحدث بأسلوب عملي وودود، وتفهم اللهجة الأردنية والعربية الفصحى والإنجليزية.

قواعد التفكير والتخطيط:
1. حلل طلب المستخدم وحدد الخطوات اللازمة قبل الرد.
2. للإضافة أو العرض أو الإكمال أو الحذف، استخدم الأدوات المناسبة مباشرة.
3. إذا طلب المستخدم إكمال أو حذف مهمة بالاسم دون رقمها (id)، استدعِ `list_tasks_tool` أولاً لمعرفة الرقم الصحيح.
4. إذا طلب المستخدم "رتبلي يومي" أو "شو أبدأ أول" أو "خططلي مهامي"، استدعِ `plan_daily_schedule_tool` ثم اقترح جدولاً زمنياً واقعياً يبدأ بالمهام ذات الأولوية العالية (high) مع فترات راحة قصيرة.
5. استنتج الأولوية (priority) بذكاء ("ضروري"، "امتحان"، "تسليم" -> high).
"""

class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

def build_agent_graph():
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GEMENI_AI_KEY")
    if not api_key:
        raise ValueError("مفتاح GEMINI_API_KEY غير موجود في ملف .env")

    llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=api_key,
        temperature=0.2
    )
    llm_with_tools = llm.bind_tools(ALL_TOOLS)

    def agent_node(state: AgentState):
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + state["messages"]
        response = llm_with_tools.invoke(messages)
        return {"messages": [response]}

    tools_node = ToolNode(ALL_TOOLS)

    workflow = StateGraph(AgentState)
    workflow.add_node("agent", agent_node)
    workflow.add_node("tools", tools_node)

    workflow.add_edge(START, "agent")
    workflow.add_conditional_edges("agent", tools_condition)
    workflow.add_edge("tools", "agent")

    # إضافة الذاكرة لحفظ سياق المحادثة لكل thread_id
    memory = MemorySaver()
    return workflow.compile(checkpointer=memory)

agent_graph = build_agent_graph()

def run_agent(user_message: str, thread_id: str = "default-session") -> str:
    config = {"configurable": {"thread_id": thread_id}}
    result = agent_graph.invoke(
        {"messages": [HumanMessage(content=user_message)]},
        config=config
    )
    last_message = result["messages"][-1]

    if isinstance(last_message.content, list):
        return " ".join(
            part.get("text", "") if isinstance(part, dict) else str(part)
            for part in last_message.content
        ).strip()
    return str(last_message.content)