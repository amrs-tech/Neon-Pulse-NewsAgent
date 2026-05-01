import pytest
import asyncio

from app.graph import AgentGraph


class FakeScout:
    async def fetch_top_news(self):
        return []


class FakeGhostwriter:
    async def generate(self, selected):
        return f"Draft for {selected['title']}"


class FakeCourier:
    async def prepare_post(self, approved_text):
        return {"message": approved_text}


def test_graph_requires_selected_item_before_ghostwriter() -> None:
    graph = AgentGraph(FakeScout(), FakeGhostwriter(), FakeCourier())

    with pytest.raises(ValueError, match="selected_item"):
        asyncio.run(graph.generate_draft({}))


def test_graph_requires_approved_text_before_courier() -> None:
    graph = AgentGraph(FakeScout(), FakeGhostwriter(), FakeCourier())

    with pytest.raises(ValueError, match="approved_text"):
        asyncio.run(graph.prepare_post({}))
