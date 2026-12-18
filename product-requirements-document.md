# Product Requirements Document (PRD)

**Title:** Supplier Details Agent  
**Date:** 2026-12-09  
**Owner:** Procurement / Supply Chain  
**Solution Category:** AI Agent

---

## Product Purpose & Value Proposition

**Elevator Pitch:**  
Procurement managers and supply chain teams spend unnecessary time logging into SAP S/4HANA just to look up supplier information. This AI agent removes that friction — users simply provide a supplier number and instantly receive complete, live supplier details in a structured table.

**Business Need:**  
Teams responsible for supplier management and procurement decisions need fast, reliable access to supplier master data. Today this requires direct system credentials and navigation through SAP screens. The agent provides a conversational, zero-credential interface to the same live data.

**Expected Value:**  
100% of supplier lookups resolved directly from SAP S/4HANA Public Cloud without manual system access, eliminating the need for multiple system logins and reducing lookup time significantly.

**Product Objectives (Prioritized):**
1. Deliver live, accurate supplier data from SAP S/4HANA Public Cloud for any valid supplier number
2. Present results in a clear tabular format suitable for procurement and supply chain decisions
3. Handle errors gracefully so users always know the status of their request

---

## Business Metrics

| Metric | Baseline | Target | Timeline | Process / Capability | Source |
|--------|----------|--------|----------|----------------------|--------|
| Supplier lookups resolved directly from SAP S/4HANA | — | 100% (no manual system access) | — | Supplier Information Management | user |

---

## User Profiles & Personas

### Primary Persona: Procurement Manager

Maria is a 38-year-old procurement manager overseeing supplier relationships for a mid-size manufacturing organisation. She processes 20–30 purchase orders per week and regularly needs to verify supplier details — payment terms, company name, account group, reconciliation account — before confirming orders. Currently she logs into SAP S/4HANA each time, navigating multiple screens. She is comfortable with business applications but values speed and accuracy above all. Her frustration: "I shouldn't need to open a separate system just to check a supplier exists and is active."

### Secondary Persona: Supply Chain Analyst

James is a 31-year-old supply chain analyst who monitors supplier performance and verifies supplier status when exceptions arise in procurement workflows. He frequently needs to look up supplier master data to validate records during exception handling. He is technically proficient but time-pressured — he needs answers quickly without switching tools.

### Other User Types

- Supply Chain Managers: oversee supplier portfolios, spot-check supplier data quality

---

## User Goals & Tasks

### For Maria (Procurement Manager):

**Goals:**
- Verify supplier details before approving a purchase order
- Confirm a supplier is active and correctly configured in SAP

**Key Tasks:**
- Provide a supplier number and retrieve full supplier master data
- Review tabular output to confirm supplier account group, company code, payment terms

### For James (Supply Chain Analyst):

**Goals:**
- Quickly resolve supplier data exceptions without switching systems
- Validate supplier records against procurement workflow requirements

**Key Tasks:**
- Look up supplier by number during exception handling
- Confirm supplier status and key attributes in real time

---

## Product Principles

1. **Source of Truth Only**: All data must come live from SAP S/4HANA Public Cloud. No caching, no mock data, no fallback to static sources.
2. **Clarity First**: Supplier data is always presented in a structured table — never as unformatted text.
3. **Fail Transparently**: When a supplier is not found or the API is unreachable, the agent communicates this clearly so users can take action.

---

## Goals and Non-Goals

### Goals (In Scope)

- Accept a supplier number as input and return live supplier details from SAP S/4HANA Public Cloud (`https://my444865.s4hana.cloud.sap`)
- Query the `API_BUSINESS_PARTNER` OData service, specifically the `A_SUPPLIER` entity
- Format and present retrieved data as a readable table
- Validate supplier number input before making an API call
- Handle API errors (supplier not found, authentication failure, connectivity issues) with clear user messages

### Non-Goals (Out of Scope)

- Creating, updating, or deleting supplier records
- Retrieving supplier invoice or financial transaction data
- Analytics, trend analysis, or supplier performance reporting
- Batch lookups for multiple suppliers simultaneously
- Integration with any system other than SAP S/4HANA Public Cloud (`my444865`)

---

## Requirements

### Must-Have Requirements

**REQ-01: Supplier Number Input**

- **Problem to Solve**: Users need a simple way to request supplier information without navigating SAP screens.
- **User Story**: As a procurement manager, I need to provide a supplier number to the agent so that I can retrieve supplier details without logging into SAP directly.
- **Acceptance Criteria**:
  - Given a user provides a valid supplier number, the agent initiates a lookup against SAP S/4HANA Public Cloud.
  - Given an invalid or empty input, the agent responds with a clear validation message before making any API call.
- **Maps to Objective**: Objective 1
- **Priority Rank**: 1

**REQ-02: Live Data Retrieval from SAP S/4HANA Public Cloud**

- **Problem to Solve**: Teams need verified, real-time supplier data — not cached or mock data — to make procurement decisions.
- **User Story**: As a supply chain analyst, I need the agent to fetch supplier data live from `https://my444865.s4hana.cloud.sap` so that I can trust the data reflects the current system state.
- **Acceptance Criteria**:
  - Given a valid supplier number, the agent calls the `API_BUSINESS_PARTNER` OData API (`A_SUPPLIER` entity) on the configured S/4HANA Public Cloud tenant.
  - The agent never returns data from a mock, cache, or any source other than the live S/4HANA system.
- **Maps to Objective**: Objective 1
- **Priority Rank**: 2

**REQ-03: Tabular Display of Supplier Details**

- **Problem to Solve**: Raw data is difficult to scan quickly; users need a structured view to make decisions efficiently.
- **User Story**: As a procurement manager, I need supplier details presented in a formatted table so that I can quickly review key fields without interpreting unstructured text.
- **Acceptance Criteria**:
  - Given a successful API response, the agent presents supplier fields (e.g., Supplier Number, Name, Account Group, Company Code, Payment Terms, Reconciliation Account, Status) in a markdown table.
  - All available fields from the `A_SUPPLIER` entity are shown; empty/null fields are displayed as `—`.
- **Maps to Objective**: Objective 2
- **Priority Rank**: 3

**REQ-04: Error Handling and User Feedback**

- **Problem to Solve**: Users must know when a lookup fails so they can act — not be left with a silent failure.
- **User Story**: As a procurement manager, I need the agent to tell me clearly when a supplier is not found or the system is unavailable so that I can escalate or retry.
- **Acceptance Criteria**:
  - Given the supplier number does not exist in S/4HANA, the agent returns a "Supplier not found" message.
  - Given an authentication or connectivity failure, the agent returns a descriptive error message and does not expose internal credentials or stack traces.
- **Maps to Objective**: Objective 3
- **Priority Rank**: 4

---

## Solution Architecture

**Architecture Overview:**  
A Python-based AI agent (A2A protocol) is deployed as the conversational interface. It is equipped with a custom MCP tool that wraps the `API_BUSINESS_PARTNER` OData API. When invoked, the agent interprets the user's supplier number input, calls the MCP tool, and formats the returned data into a table.

**Key Components:**

- **Python AI Agent (A2A)**: Receives user input, orchestrates tool calls, formats and returns the response
- **Custom MCP Tool — `get_supplier_details`**: Wraps the `API_BUSINESS_PARTNER` OData API (`A_SUPPLIER` entity) on SAP S/4HANA Public Cloud; generated from the EDMX spec using the MCP translation file approach
- **SAP S/4HANA Public Cloud (`my444865.s4hana.cloud.sap`)**: Live data source; queried on every request with no caching

**Integration Points:**

- SAP S/4HANA Public Cloud: OData v2 read access to `A_SUPPLIER` entity via `API_BUSINESS_PARTNER`; outbound only (read); on every agent invocation

**Deployment Environments:**

- Production: Connected to `https://my444865.s4hana.cloud.sap`; no dev/QA data isolation specified; credentials managed via secure environment configuration

---

## Agent Extensibility & Instrumentation

**Agent Extensibility:**  
The agent is designed with extension points to support future capabilities:
- Additional OData entities from `API_BUSINESS_PARTNER` (e.g., `A_BusinessPartner`, `A_SupplierCompany`, `A_SupplierPurchasingOrg`) can be added as separate MCP tools without modifying the agent core.
- New supplier-related APIs can be registered as additional MCP tools and surfaced to the agent via the tool registry.

**Business Step Instrumentation:**  
All key business steps are instrumented with structured log statements for observability in production. Log pattern: `[MILESTONE_ID].[achieved|missed]: [description]`

---

## Automation & Agent Behaviour

**Automation Level:** Autonomous agent (fully autonomous for read-only supplier lookups)

**Actions the system performs without human approval:**
- Calling `API_BUSINESS_PARTNER` on SAP S/4HANA Public Cloud to retrieve supplier data
- Formatting and returning the tabular result

**Actions that require human review or approval:**
- None for this read-only scope

**Model or engine used:** SAP Generative AI Hub (LLM for intent resolution and response formatting)

**Knowledge & data sources accessed:**
- SAP S/4HANA Public Cloud (`my444865.s4hana.cloud.sap`): supplier master data via `API_BUSINESS_PARTNER / A_SUPPLIER`; read-only; owned by the ERP team

**Tools or connectors invoked:**
- `get_supplier_details` MCP tool: reads `A_SUPPLIER` entity from `API_BUSINESS_PARTNER` on S/4HANA Public Cloud; read-only; no side effects

**Guardrails & fail-safes:**
- The agent performs read-only operations only — no create, update, or delete actions are permitted
- Supplier number is validated before any API call is made
- Authentication errors and API failures are caught and surfaced as user-friendly messages; credentials are never exposed
- If the API is unreachable, the agent informs the user and does not retry indefinitely

---

## Milestones

### M1: Input Received

- **Description**: The user has provided a supplier number to the agent
- **Achieved when**: A non-empty supplier number is extracted from the user's message
- **Log on achievement**: `M1.achieved: supplier number received from user input`
- **Log on miss**: `M1.missed: no supplier number found in user input — validation message returned`

### M2: API Call Executed

- **Description**: The agent has invoked the `get_supplier_details` MCP tool against the live S/4HANA system
- **Achieved when**: The MCP tool call to `API_BUSINESS_PARTNER / A_SUPPLIER` is dispatched successfully
- **Log on achievement**: `M2.achieved: API_BUSINESS_PARTNER call dispatched for supplier {supplier_number}`
- **Log on miss**: `M2.missed: MCP tool invocation failed before reaching S/4HANA — error: {error_message}`

### M3: Data Retrieved

- **Description**: A live supplier record has been returned from SAP S/4HANA Public Cloud
- **Achieved when**: The OData response contains a valid `A_SUPPLIER` record
- **Log on achievement**: `M3.achieved: supplier record retrieved from S/4HANA for supplier {supplier_number}`
- **Log on miss**: `M3.missed: no supplier record returned — supplier not found or empty response`

### M4: Result Presented

- **Description**: The agent has formatted and returned the supplier details as a table
- **Achieved when**: A formatted markdown table is returned to the user
- **Log on achievement**: `M4.achieved: supplier details table presented to user`
- **Log on miss**: `M4.missed: result formatting failed — raw data could not be rendered as table`

---

## Risks, Assumptions, and Dependencies

### Risks

- **API Authentication**: The agent requires valid credentials (Basic Auth or OAuth) to connect to `my444865.s4hana.cloud.sap`. Misconfigured credentials will block all lookups.
- **API Field Coverage**: Not all supplier fields in the UI may be exposed via the `A_SUPPLIER` OData entity — some fields may require additional entities (`A_SupplierCompany`, `A_SupplierPurchasingOrg`).

### Assumptions

- The `API_BUSINESS_PARTNER` service is enabled and accessible on the target S/4HANA Public Cloud tenant.
- Credentials with read access to `A_SUPPLIER` will be provided for agent configuration.
- The supplier number format used by the target system is numeric (SAP standard 10-digit format).

### Dependencies

- SAP S/4HANA Public Cloud tenant `my444865` must be accessible from the deployment environment.
- MCP translation file must be generated from the `API_BUSINESS_PARTNER` EDMX specification.

---

## Appendix

### References

- API: `sap.s4:apiResource:API_BUSINESS_PARTNER:v1` — SAP Business Accelerator Hub
- S/4HANA Public Cloud tenant: `https://my444865.s4hana.cloud.sap`
- OData Entity: `A_SUPPLIER` (Supplier master data)
- Architecture: Source to Pay — Manage Suppliers and Networked Collaboration (BPS-332)
