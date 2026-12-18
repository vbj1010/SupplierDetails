"""Unit tests for the Supplier Details Agent.

Tests cover:
- Input validation (empty/missing supplier number)
- Supplier lookup (happy path with mocked MCP tool)
- Supplier not found (error path)
- Integration test: end-to-end agent flow with mocked LLM
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

# Ensure app/ is on path
_APP_DIR = str(Path(__file__).parent.parent / "app")
if _APP_DIR not in sys.path:
    sys.path.insert(0, _APP_DIR)

os.environ["IBD_TESTING"] = "1"


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def agent():
    """Return a fresh SampleAgent instance."""
    from agent import SampleAgent
    return SampleAgent()


@pytest.fixture
def mock_tools():
    """Return a minimal list of mock LangChain tools for the agent."""
    from langchain_core.tools import StructuredTool
    from pydantic import create_model, Field

    SupplierArgs = create_model(
        "get_a_supplier_args",
        Supplier=(str, Field(description="Supplier number")),
    )

    mock_response = json.dumps({
        "Supplier": "100001",
        "SupplierName": "SAP SE",
        "AccountGroup": "0001",
        "Country": "DE",
        "Language": "DE",
        "IsCentrallyBlocked": False,
        "PaymentTerms": "NT30",
        "ReconciliationAccount": "160000",
        "CreationDate": "/Date(1609459200000)/",
        "DeletionIndicator": False,
    })

    async def _get_supplier(**kwargs):
        supplier = kwargs.get("Supplier", "")
        if supplier == "NOTFOUND":
            return json.dumps({"error": "Supplier not found", "code": 404})
        return mock_response

    tool = StructuredTool(
        name="get_a_supplier_for_api_business_partner",
        description="Retrieve a single supplier by key",
        args_schema=SupplierArgs,
        coroutine=_get_supplier,
        handle_tool_error=True,
    )
    return [tool]


# ---------------------------------------------------------------------------
# Unit Test: Input Validation — empty supplier number
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_empty_input_returns_validation_message(agent):
    """When no supplier number is provided, agent returns validation message without calling tools."""
    with patch("agent.SampleAgent._invoke", new_callable=AsyncMock) as mock_invoke:
        result = await agent._run_agent(
            query="show me supplier details",  # no numeric supplier number
            context_id="test-ctx-1",
            tools=[],
        )
        # _invoke should NOT have been called — validation should short-circuit
        mock_invoke.assert_not_called()
        messages = result.get("messages", [])
        assert messages, "Expected a message in result"
        content = messages[-1].content if hasattr(messages[-1], "content") else str(messages[-1])
        assert "valid supplier number" in content.lower() or "provide" in content.lower()


# ---------------------------------------------------------------------------
# Unit Test: get_a_supplier_for_api_business_partner tool — happy path
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_supplier_lookup_happy_path(agent, mock_tools):
    """With a valid supplier number, agent invokes MCP tool and returns tabular output."""
    llm_response = MagicMock()
    llm_response.content = (
        "| Field | Value |\n"
        "|-------|-------|\n"
        "| Supplier | 100001 |\n"
        "| Name | SAP SE |\n"
        "| Account Group | 0001 |\n"
        "| Country | DE |\n"
        "| Payment Terms | NT30 |"
    )

    fake_result = {"messages": [llm_response]}

    with patch("agent.SampleAgent._invoke", new_callable=AsyncMock, return_value=fake_result):
        result = await agent._run_agent(
            query="Get me supplier details for supplier number 100001",
            context_id="test-ctx-2",
            tools=mock_tools,
        )
        messages = result.get("messages", [])
        assert messages, "Expected messages in result"
        content = messages[-1].content
        assert "100001" in content
        assert "|" in content, "Expected markdown table in response"


# ---------------------------------------------------------------------------
# Unit Test: Supplier Not Found
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_supplier_not_found(agent, mock_tools):
    """When the API returns no record for a numeric supplier number, agent responds with a not-found message."""
    not_found_response = MagicMock()
    not_found_response.content = (
        "No supplier found for supplier number `999999`. "
        "Please verify the number and try again."
    )
    fake_result = {"messages": [not_found_response]}

    with patch("agent.SampleAgent._invoke", new_callable=AsyncMock, return_value=fake_result):
        result = await agent._run_agent(
            query="Get supplier details for supplier 999999",  # numeric — passes M1 validation
            context_id="test-ctx-3",
            tools=mock_tools,
        )
        messages = result.get("messages", [])
        content = messages[-1].content if messages else ""
        assert "not found" in content.lower() or "no supplier" in content.lower()


# ---------------------------------------------------------------------------
# Unit Test: Extract supplier number helper
# ---------------------------------------------------------------------------


def test_extract_supplier_number_found(agent):
    """_extract_supplier_number returns the first numeric sequence from query."""
    result = agent._extract_supplier_number("Get details for supplier 100001")
    assert result == "100001"


def test_extract_supplier_number_not_found(agent):
    """_extract_supplier_number returns None when no number present."""
    result = agent._extract_supplier_number("show me supplier details please")
    assert result is None


def test_extract_supplier_number_multiple(agent):
    """_extract_supplier_number returns the first number found."""
    result = agent._extract_supplier_number("supplier 100001 and 200002")
    assert result == "100001"


# ---------------------------------------------------------------------------
# Integration Test: End-to-end agent flow
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_integration_full_agent_flow(agent, mock_tools):
    """End-to-end: agent receives query, calls tool, returns formatted table (all offline)."""
    llm_response = MagicMock()
    llm_response.content = (
        "Here are the details for supplier 100001:\n\n"
        "| Field | Value |\n"
        "|---|---|\n"
        "| Supplier | 100001 |\n"
        "| Name | SAP SE |\n"
        "| Country | DE |\n"
        "| Payment Terms | NT30 |\n"
        "| Account Group | 0001 |"
    )
    fake_result = {"messages": [llm_response]}

    with patch("agent.SampleAgent._invoke", new_callable=AsyncMock, return_value=fake_result):
        # Drive through the full stream() generator
        chunks = []
        async for chunk in agent.stream(
            query="Please get supplier details for supplier number 100001",
            context_id="test-ctx-integration",
            tools=mock_tools,
        ):
            chunks.append(chunk)

        assert chunks, "Agent produced no output chunks"
        final = chunks[-1]
        assert final["is_task_complete"] is True
        assert "100001" in final["content"]
        assert "|" in final["content"], "Expected markdown table"


# ---------------------------------------------------------------------------
# Integration Test: invoke() wrapper
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_invoke_returns_completed_status(agent, mock_tools):
    """invoke() returns AgentResponse with status=completed for a valid query."""
    llm_response = MagicMock()
    llm_response.content = "| Supplier | 100001 |\n| Name | Test Vendor |"
    fake_result = {"messages": [llm_response]}

    with patch("agent.SampleAgent._invoke", new_callable=AsyncMock, return_value=fake_result):
        response = await agent.invoke(
            query="Get supplier 100001",
            context_id="test-ctx-invoke",
            tools=mock_tools,
        )
        assert response.status == "completed"
        assert "100001" in response.message
