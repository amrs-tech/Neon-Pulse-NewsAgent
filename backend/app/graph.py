from __future__ import annotations

from .courier import CourierAgent
from .ghostwriter import GhostwriterAgent
from .models import AgentFlowState
from .scout import ScoutAgent


class AgentGraph:
    def __init__(self, scout: ScoutAgent, ghostwriter: GhostwriterAgent, courier: CourierAgent) -> None:
        self.scout = scout
        self.ghostwriter = ghostwriter
        self.courier = courier
        self.compiled = self._build_langgraph()

    def _build_langgraph(self):
        try:
            from langgraph.graph import END, StateGraph
        except ImportError:
            return None

        graph = StateGraph(AgentFlowState)
        graph.add_node("scout", self._scout_node)
        graph.add_node("ghostwriter", self._ghostwriter_node)
        graph.add_node("courier", self._courier_node)
        graph.set_entry_point("scout")
        graph.add_edge("scout", "ghostwriter")
        graph.add_edge("ghostwriter", "courier")
        graph.add_edge("courier", END)
        return graph.compile()

    async def _scout_node(self, state: AgentFlowState) -> AgentFlowState:
        return {**state, "news_items": await self.scout.fetch_top_news()}

    async def _ghostwriter_node(self, state: AgentFlowState) -> AgentFlowState:
        selected = state.get("selected_item")
        if selected is None:
            raise ValueError("selected_item is required before Ghostwriter runs.")
        return {**state, "draft_text": await self.ghostwriter.generate(selected)}

    async def _courier_node(self, state: AgentFlowState) -> AgentFlowState:
        approved_text = state.get("approved_text")
        if not approved_text:
            raise ValueError("approved_text is required before Courier runs.")
        return {**state, "courier_result": await self.courier.prepare_post(approved_text)}

    async def scout_news(self) -> AgentFlowState:
        return await self._scout_node({})

    async def generate_draft(self, state: AgentFlowState) -> AgentFlowState:
        return await self._ghostwriter_node(state)

    async def prepare_post(self, state: AgentFlowState) -> AgentFlowState:
        return await self._courier_node(state)
