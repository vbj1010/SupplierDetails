# Specification: supplier-details-agent

> **Guidelines**: Read all applicable guidelines before executing ANY tasks below:
> - [guidelines.md](../guidelines.md) — Universal execution rules
> - [guidelines-agent.md](../guidelines-agent.md) — Universal agent patterns
> - [guidelines-agent-python.md](../guidelines-agent-python.md) — Python implementation details
> - [guidelines-agent-skills.md](../guidelines-agent-skills.md) — Runtime skills patterns
> - [guidelines-agent-mcp.md](../guidelines-agent-mcp.md) — MCP integration patterns

---

## Basic Setup

- [x] Read `product-requirements-document.md` and `intent.md` to understand the full context before starting
- [x] Bootstrap agent code in `assets/supplier-details-agent/` using instructions from the sap-agent-bootstrap section (invoke from inside `assets/supplier-details-agent/`, use copy commands — do NOT create files manually)
- [x] Install dependencies, validate the agent starts and responds at `/.well-known/agent.json`

---

## Runtime Skills

No runtime skills are required for this agent. The workflow is a single-step lookup (supplier number → API call → table). The system prompt is sufficient.

---

## Project-Specific Tasks

### Agent Identity & System Prompt

- [x] Set the agent name to `Supplier Details Agent` and description to `Fetches live supplier details from SAP S/4HANA Public Cloud by supplier number and returns them in a table`
- [x] Write the system prompt in `assets/supplier-details-agent/app/agent.py` with the following instructions:
  - You are a Supplier Details Agent. When a user provides a supplier number, fetch the supplier's details from SAP S/4HANA Public Cloud and return them in a formatted markdown table.
  - IMPORTANT: You MUST use the MCP tool to retrieve live supplier data. Never fabricate, guess, or invent data. Relay tool errors verbatim without adding suggestions.
  - Only fetch data from the live SAP S/4HANA system. Do not use mock, cached, or generic data under any circumstances.
  - When calling the supplier lookup tool, pass the supplier number exactly as provided by the user.
  - Present the results as a markdown table with clear column headers. If a field value is null or empty, display `—`.
  - If the supplier is not found, respond clearly: "No supplier found for supplier number `{number}`. Please verify the number and try again."
  - If the tool returns an error, report the error message exactly as received. Do not suggest workarounds.
  - When calling tools that support pagination, always set the page size parameter (top, limit, etc.) to a maximum of 100 items to prevent context overflow.

### Input Validation

- [x] Ensure the agent validates the supplier number before calling the MCP tool:
  - Supplier number must be non-empty
  - If input is missing or invalid, return: "Please provide a valid supplier number to look up."
  - Do not call the MCP tool if input validation fails (log `M1.missed`)

### Supplier Data Retrieval via MCP Tool

- [x] Wire the `get_supplier_details` MCP tool (generated from `API_BUSINESS_PARTNER`) to retrieve the `A_SUPPLIER` entity by supplier number
- [x] The MCP tool must call the live endpoint on `https://my444865.s4hana.cloud.sap` — no fallback, no mock in production
- [x] Filter the OData query to fetch a single supplier record using the supplier number as the key field (`Supplier`)
- [x] Retrieve all available fields from the `A_SUPPLIER` entity, including but not limited to:
  - `Supplier` (Supplier Number)
  - `SupplierName` (Name)
  - `AccountGroup` (Account Group)
  - `Country` / `CountryName`
  - `Language`
  - `IsCentrallyBlocked`
  - `PaymentTerms`
  - `ReconciliationAccount`
  - `CreationDate`

### Tabular Output Formatting

- [x] Format the retrieved supplier record as a markdown table with two columns: `Field` and `Value`
- [x] Display all non-empty fields; replace null/empty values with `—`
- [x] The table must be readable in a conversational UI — no raw JSON in the response

### Error Handling

- [x] Handle "supplier not found" (HTTP 404 / empty OData result): return a clear user-facing message
- [x] Handle authentication/connectivity failures: return a descriptive error without exposing credentials or stack traces
- [x] Handle unexpected API errors: relay the error message verbatim

---

## Data Dependencies

No Data Product ORD IDs. API integration via MCP translation file (Path A).

## MCP API Scope

```
MCP API: sap.s4:apiResource:API_BUSINESS_PARTNER:v1
MCP tool scope: read-only
Resources in scope: A_Supplier
```

---

## Business Instrumentation

- [x] Implement business step instrumentation for all 4 milestones from the PRD using structured logging and OpenTelemetry spans:

  | Milestone | Log on Achievement | Log on Miss |
  |-----------|-------------------|-------------|
  | M1: Input Received | `M1.achieved: supplier number received from user input` | `M1.missed: no supplier number found in user input — validation message returned` |
  | M2: API Call Executed | `M2.achieved: API_BUSINESS_PARTNER call dispatched for supplier {supplier_number}` | `M2.missed: MCP tool invocation failed before reaching S/4HANA — error: {error_message}` |
  | M3: Data Retrieved | `M3.achieved: supplier record retrieved from S/4HANA for supplier {supplier_number}` | `M3.missed: no supplier record returned — supplier not found or empty response` |
  | M4: Result Presented | `M4.achieved: supplier details table presented to user` | `M4.missed: result formatting failed — raw data could not be rendered as table` |

- [x] Extract business logic from `stream()` into a plain async helper to avoid `GeneratorExit` context errors (see `guidelines-agent-python.md`)
- [x] Verify `bootstrap(app)` is called after `app = server.build()` in `main.py`

---

## MCP Tool Integration

> Read [guidelines-agent-mcp.md](../guidelines-agent-mcp.md) for complete MCP integration patterns.

- [x] Confirm `api-discovery-results.md` exists at workspace root with ORD ID `sap.s4:apiResource:API_BUSINESS_PARTNER:v1`
- [x] Invoke `mcp-translation-file` skill with the spec file at `specification/supplier-details-agent/api-specs/api-spec.edmx` (OData / EDMX), ORD ID `sap.s4:apiResource:API_BUSINESS_PARTNER:v1`, scoped to `A_Supplier` entity (read-only)
- [x] Invoke `setup-solution` skill to create and register the generated MCP server asset
- [x] Wire MCP tool loading in `agent.py` using `get_mcp_tools()` from the `mcp_tools` module — NEVER import directly from `sap_cloud_sdk.agentgateway`, NEVER use direct HTTP clients
- [x] Read the generated `asset.yaml` for the MCP server and copy the exact `ordId` value into the agent's `asset.yaml` under `requires`:
  ```bash
  grep '^ordId:' assets/<mcp-server-asset-name>/asset.yaml
  ```
- [x] Add MCP server dependency to `assets/supplier-details-agent/asset.yaml` under `requires`:
  ```yaml
  requires:
    - name: supplier-details-mcp-server
      kind: mcp-server
      ordId: <exact-ord-id-from-generated-asset-yaml>
  ```
- [x] Generate `mcp-mock.json` using the `mcp-mock-config` skill after MCP translation and setup-solution complete

---

## Testing

> See [guidelines-agent-python.md](../guidelines-agent-python.md) for Python testing setup and patterns.

- [x] `conftest.py` sets only `IBD_TESTING=true` — this causes the agent to use mock MCP tool results during tests
- [x] Write unit test for `get_supplier_details` MCP tool — test with a valid supplier number, assert tabular output is returned
- [x] Write unit test for input validation — test with empty input, assert validation message is returned without API call
- [x] Write unit test for "supplier not found" error path — assert user-friendly message is returned
- [x] Write one integration test: end-to-end agent flow with mocked LLM responses and mocked MCP server (must run offline)
- [x] Run `pytest` from `assets/supplier-details-agent/` (no args, no extra flags — `pytest.ini` configures everything)
- [x] If coverage < 70%, add tests until threshold is met
- [x] Run `pytest` again from `assets/supplier-details-agent/` (no args) to generate final `test_report.json`
- [x] Verify `test_report.json` exists in `assets/supplier-details-agent/`
