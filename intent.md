# Supplier Details Agent

## Business challenge

Build an AI agent that fetches supplier details from SAP S/4HANA Public Cloud (https://my444865.s4hana.cloud.sap) using the API_BUSINESS_PARTNER API (entity A_SUPPLIER). When a user provides a supplier number, the agent returns the exact supplier information from the live source system in a tabular format — no mock or generic data.

## Business Goals & Success Criteria

| Metric | Baseline | Target | Timeline | Process / Capability | Source |
|--------|----------|--------|----------|----------------------|--------|
| Supplier lookups resolved directly from SAP S/4HANA | — | 100% (no manual system access) | — | Supplier Information Management | user |

## Key Milestones

1. **Input Received** — User provides a supplier number to the agent
2. **API Call Executed** — Agent invokes the API_BUSINESS_PARTNER / A_SUPPLIER endpoint on https://my444865.s4hana.cloud.sap
3. **Data Retrieved** — Live supplier record returned from the source system
4. **Result Presented** — Agent formats and displays supplier details in a table

## Business Architecture (RBA)

### End-to-End Process

Source to Pay (E2E)

### Process Hierarchy

```
Source to Pay (E2E)
└── Manage Suppliers and Collaboration
    └── Manage Suppliers and Networked Collaboration (BPS-332)
        └── Manage Supplier Information
        └── Evaluate Supplier Performance
└── Source to Contract
    └── Manage Procurement Contracts (BPS-328)
        └── Manage Procurement Contracts
```

### Summary

Fetching supplier details via supplier number maps to the "Manage Supplier Information" business activity within the Source to Pay E2E process, specifically under "Manage Suppliers and Networked Collaboration" (BPS-332), enabling procurement and supply chain teams to access accurate supplier data.

## Fit Gap Analysis

| Requirement (business) | Standard asset(s) found | API ORD ID | MCP Server ORD ID | MCP Server Version | Webhook API ORD ID | Data Product ORD ID | Gap? | Notes / assumptions |
|------------------------|------------------------|------------|-------------------|--------------------|--------------------|---------------------|------|---------------------|
| Retrieve supplier details by supplier number from SAP S/4HANA | Business Partner (A2X) OData API | `sap.s4:apiResource:API_BUSINESS_PARTNER:v1` | — | — | — | — | Yes | No pre-built MCP server; custom MCP translation file needed |
| Present supplier data in tabular format | Agent response formatting | — | — | — | — | — | No | Handled by agent response logic |

### Key findings

- The `API_BUSINESS_PARTNER:v1` OData API is available in the customer's S/4HANA Public Cloud landscape.
- No pre-built MCP server exists for this API — a custom MCP translation file must be generated from the EDMX spec.
- The A_SUPPLIER entity provides the required supplier master data fields.
- The agent must connect live to https://my444865.s4hana.cloud.sap — no mock or fallback data.
- Two on-premise API variants (`OP_API_BUSINESS_PARTNER_SRV:v1`) are marked unavailable and must not be used.

## Recommendations

### Supplier Details AI Agent

#### Executive Summary

Pro-code Python agent fetching live supplier data via S/4HANA OData API

#### Recommended Solution

Build a Python-based AI agent (A2A protocol) with a custom MCP tool that wraps the `API_BUSINESS_PARTNER` OData service (entity `A_SUPPLIER`) on SAP S/4HANA Public Cloud. The agent accepts a supplier number as input, queries the live system at https://my444865.s4hana.cloud.sap, and returns the supplier details in a formatted table.

#### Problem Statement

Procurement managers and supply chain teams currently need direct system access to look up supplier details in SAP S/4HANA. This creates friction, requires system credentials, and slows down decision-making for order placement and supplier status verification.

#### Affected User Roles

- Procurement managers
- Supply chain teams

#### Important factors

##### Direct source system access

All data is fetched live from https://my444865.s4hana.cloud.sap — no caching, no mock data, no manual export required.

##### Tabular output

Supplier details are returned in a structured table for readability and decision support.

#### Potential risks

##### API authentication and connectivity

The agent requires valid credentials/certificate configuration to connect to the S/4HANA Public Cloud tenant.

#### Recommended solution category

AI Agent

#### Intent fit
95%
