# SQL Knowledge Graph Copilot

An AI-powered natural-language-to-SQL assistant for exploring a
relational MySQL booking-management database. The project combines
LLM-based SQL generation with schema-aware retrieval, knowledge-graph
context, SQL validation, read-only query execution, and business-rule
grounding.

> **Project status:** Core pipeline has been developed and tested with
> several business questions. A Streamlit interface and additional
> reliability/evaluation upgrades are the planned next phase. This
> README describes the implementation and decisions established so far;
> features marked *planned* are not claimed as completed.

## Table of Contents
 
-   [Overview](#overview)
-   [Problem Statement](#problem-statement)
-   [Project Goals](#project-goals)
-   [How It Works](#how-it-works)
-   [Current Architecture](#current-architecture)
-   [Technology Stack](#technology-stack)
-   [Database and Business Context](#database-and-business-context)
-   [Knowledge Graph and Schema
    Context](#knowledge-graph-and-schema-context)
-   [Natural-Language-to-SQL
    Workflow](#natural-language-to-sql-workflow)
-   [Business Rules](#business-rules)
-   [Example Questions and Results](#example-questions-and-results)
-   [SQL Safety and Reliability](#sql-safety-and-reliability)
-   [Project Structure](#project-structure)
-   [Setup and Configuration](#setup-and-configuration)
-   [Running the Project](#running-the-project)
-   [Known Limitations](#known%20Limitations)
-   [Roadmap](#roadmap)
-   [Learning Outcomes](#learning-outcomes)

## Overview

SQL Knowledge Graph Copilot lets a user ask business questions in plain
English and receive database-backed answers without manually writing
SQL.

Instead of sending an entire database schema to an LLM and hoping it
produces correct SQL, the project builds database context, identifies
relevant tables and relationships, applies business definitions,
generates SQL, validates it, and executes it against MySQL.

The project is intended to demonstrate a practical AI engineering
workflow involving:

-   Natural-language-to-SQL generation
-   Relational schema understanding
-   Knowledge-graph-inspired schema retrieval
-   LLM integration using Gemini
-   SQL parsing and validation using SQLGlot
-   MySQL query execution
-   Business-rule-aware analytics
-   Interactive data exploration (Streamlit UI planned)

## Problem Statement

Business data is often stored across multiple relational tables.
Answering a question such as "Which business owners generate the most
revenue from completed bookings?" can require understanding several
tables, their relationships, status fields, and the correct definition
of revenue.

A basic text-to-SQL system may produce SQL that:

-   References tables or columns that do not exist
-   Uses incorrect join paths
-   Counts duplicated rows after one-to-many joins
-   Applies the wrong booking or payment status
-   Calculates a metric using an inconsistent business definition
-   Executes successfully but returns a misleading result

This project aims to reduce those issues by grounding SQL generation in
database structure and explicit business rules, then validating the
generated query before execution.

## Project Goals

1.  Let users query a MySQL database using natural language.
2.  Retrieve relevant schema and relationship information for each
    question.
3.  Use an LLM to generate SQL that matches the retrieved database
    context.
4.  Parse and validate generated SQL before running it.
5.  Execute queries in a read-only analytics workflow.
6.  Apply business definitions consistently.
7.  Return understandable results and explain the generated SQL.
8.  Provide a foundation for evaluation, error correction, and a
    user-friendly UI.

## How It Works

At a high level:

``` text
User's business question
        |
        v
Prepare database context
        |
        v
Retrieve relevant schema / relationships / rules
        |
        v
Generate SQL with Gemini
        |
        v
Parse and validate SQL with SQLGlot
        |
        v
Execute approved read-only query in MySQL
        |
        v
Return rows and answer
```

The current workflow includes database-context preparation, Gemini SQL
generation, SQL validation, and query execution. A richer
retrieval-and-verification orchestrator is part of the planned
architecture.

## Current Architecture

### 1. MySQL database

The project uses MySQL 8.0 and a booking-management database named
`booking_management_db`. It contains related entities such as customers,
businesses, business owners, bookings, services, payments, reviews,
employees, locations, and availability.

### 2. Schema/context preparation

The application inspects database schema information and prepares
context for the LLM. This context helps Gemini understand available
tables, columns, and relationships rather than guessing from the user's
question alone.

A schema document (`database_schema.md`) has been generated as part of
the development workflow.

### 3. Knowledge graph

The project uses a graph-based representation of schema relationships to
support understanding of how tables connect. The graph helps reason
about join paths and identify tables relevant to a business question.

The graph is focused on database structure and relationships; it is not
currently described as a graph of all business records.

### 4. Gemini SQL generation

Gemini receives the user's question along with prepared database context
and generates SQL.

The generated SQL is inspected before execution. The project logs the
generated statement during development to make it easier to debug and
improve prompts.

### 5. SQLGlot validation

SQLGlot is used to parse and validate SQL syntax and support checks on
the generated statement. Parsing helps catch malformed SQL before it
reaches the database.

### 6. MySQL execution

Validated queries are executed against MySQL to retrieve actual results.
The intended analytics workflow is read-only; database credentials
should be configured with only the permissions required for querying.

### 7. Business-rule grounding

A business-rules document (`business_rules.md`) captures definitions
that should be followed by generated queries. This prevents the LLM from
independently inventing metric definitions.

## Technology Stack

  -----------------------------------------------------------------------
  Technology                          Purpose
  ----------------------------------- -----------------------------------
  Python                              Main application and orchestration

  MySQL 8.0                           Relational database and query
                                      execution

  Gemini API                          Natural-language understanding and
                                      SQL generation

  NetworkX                            Graph representation and traversal
                                      of schema relationships

  SQLGlot                             SQL parsing and validation

  Pandas                              Tabular result handling where used

  Streamlit                           Planned interactive user interface
  -----------------------------------------------------------------------

## Database and Business Context

The database is `booking_management_db`, a synthetic booking-management
system designed for business analytics and multi-table questions.

The schema includes 10 tables:

  Table               Role
  ------------------- ------------------------------------------
  `availability`      Availability information
  `bookings`          Booking records and booking status
  `business_owners`   Business owner information
  `businesses`        Businesses and their owner relationships
  `customers`         Customer records
  `employees`         Employee records
  `locations`         Location data
  `payments`          Payment records and payment status
  `reviews`           Customer reviews
  `services`          Services offered by businesses

The database contains interconnected records, so analytical questions
often require joining multiple tables and aggregating data at the
correct level.

## Knowledge Graph and Schema Context

The schema graph represents entities such as tables and the
relationships between them. It is used to understand which tables may be
needed to answer a question and how those tables can be connected.

For example, a question about revenue by business owner may require a
path through:

``` text
business_owners
      |
      v
 businesses
      |
      v
  bookings
      |
      v
  payments
```

The exact join keys must be taken from the actual database schema, not
assumed from this illustrative diagram.

The retrieval process should aim to provide Gemini with:

-   Relevant table names
-   Relevant columns
-   Primary and foreign-key relationships
-   A valid join path
-   Applicable business rules

This is more scalable than including every table and column in every
prompt.

## Natural-Language-to-SQL Workflow

The current development workflow follows these steps:

1.  Receive a natural-language business question.
2.  Build or prepare database context.
3.  Send the question and context to Gemini.
4.  Receive generated SQL.
5.  Parse and validate the SQL.
6.  Execute the query against MySQL.
7.  Display or inspect the returned rows.

### Example

**Question:**

> Which business owners have the highest average revenue per completed
> booking, and how many completed bookings do they have?

The question requires the system to identify business owners,
businesses, completed bookings, and paid payment records. It also
requires care when aggregating payments so that multiple payment rows do
not inflate booking counts or revenue.

The project has successfully generated and executed SQL for this type of
question during development.

## Business Rules

Business definitions are important because a technically valid query can
still produce the wrong business answer.

The current documented rule includes:

-   **Revenue:** `SUM(payments.amount)` where `payment_status = 'paid'`.
-   **Completed-booking analysis:** Exclude cancelled bookings from
    completed-booking analysis; use the actual completed status defined
    in the database.

The exact status values should be verified against the database and
centralized in `business_rules.md`.

For metrics involving revenue per booking, aggregate payment amounts at
the booking level before calculating averages or counts when the data
model permits multiple payment rows per booking. This avoids duplication
caused by one-to-many joins.

## Example Questions and Results

The project has been tested with multi-table business questions.

### Highest-revenue business owner

A development test for the question "Which business owner has the
highest revenue?" returned:

-   Owner: Siddharth Patil
-   Total revenue: 100,200.00

The calculation followed the documented paid-payment revenue rule.

### Highest-revenue businesses with completed bookings

A test query for the highest-revenue businesses with completed bookings
returned:

-   Business: Style Nail Bar
-   Location: Indore
-   Revenue: 67,850
-   Completed bookings: 24

These are results from the project's development test data, not claims
about real businesses.

## SQL Safety and Reliability

SQL generated by an LLM should be treated as untrusted until validated.

The project includes SQL parsing/validation and is designed for
read-only query execution. For a production deployment, the following
safeguards should be enforced:

-   Use a dedicated MySQL account with `SELECT` permissions only.
-   Reject statements that modify data or database structure.
-   Allow only one statement per request.
-   Set query execution timeouts and row limits.
-   Validate table and column references against the schema.
-   Avoid exposing credentials, API keys, or sensitive records in
    prompts and logs.
-   Keep database credentials and Gemini API keys in environment
    variables.
-   Log errors and query metadata without unnecessarily storing
    sensitive data.

SQLGlot parsing is one layer of protection; it is not a substitute for
database permissions or a complete security policy.

## Project Structure

The exact folder layout may evolve as the application is modularized.
The following is a suggested organization for the current and planned
components:

``` text
sql-copilot/
├── app.py                       # Planned Streamlit entry point
├── config.py                    # Configuration and environment settings
├── database/
│   └── mysql_connection.py       # MySQL connection helpers
├── copilot/
│   ├── orchestrator.py          # End-to-end question workflow
│   ├── graph_builder.py         # Schema graph construction
│   ├── schema_retriever.py      # Relevant schema retrieval
│   ├── sql_generator.py          # Gemini SQL generation
│   ├── sql_validator.py         # SQLGlot validation
│   ├── query_executor.py        # Read-only execution
│   ├── business_rules.py        # Metric and business definitions
│   └── answer_generator.py      # Result explanation (planned)
├── evaluation/
│   ├── test_questions.json      # Benchmark questions (planned)
│   └── evaluate.py              # Evaluation runner (planned)
├── database_schema.md            # Extracted schema documentation
├── business_rules.md             # Business definitions
├── requirements.txt
└── README.md
```

This is an architectural proposal, not a claim that every listed file
already exists in the current repository. Preserve and reuse the
existing working modules when implementing this structure.

## Setup and Configuration

### Prerequisites

-   Python 3.10+ (use the version compatible with your installed
    dependencies)
-   MySQL 8.0
-   A Gemini API key
-   Access to the `booking_management_db` database

### Install dependencies

Create and activate a virtual environment:

``` bash
python -m venv .venv
```

Windows:

``` bash
.venv\Scripts\activate
```

Install the project's dependencies:

``` bash
pip install -r requirements.txt
```

If the current repository does not yet have a complete
`requirements.txt`, install the packages used by the existing code,
including the MySQL connector, Gemini SDK, NetworkX, and SQLGlot. Add
Streamlit when implementing the UI.

### Environment variables

Create a local `.env` file (do not commit it):

``` env
GEMINI_API_KEY=your_gemini_api_key
DB_HOST=localhost
DB_PORT=3306
DB_NAME=booking_management_db
DB_USER=your_read_only_user
DB_PASSWORD=your_database_password
```

Use the variable names expected by your existing configuration code. If
they differ, update this example accordingly.

Add `.env` to `.gitignore` and never place real credentials in the
README or source control.

## Running the Project

Run the current Python entry point used in your repository. During
development, the application should print or log:

-   The user's question
-   Context preparation status
-   Generated SQL
-   Validation result
-   Execution result or error

Once the Streamlit interface is added, the intended command will be:

``` bash
streamlit run app.py
```

The Streamlit command is part of the planned UI workflow until `app.py`
is implemented and connected to the existing pipeline.

## Known Limitations

-   LLM-generated SQL can be logically incorrect even when it parses and
    executes.
-   Join paths and aggregation grain need careful validation, especially
    across one-to-many relationships.
-   Business status values must match the database's actual stored
    values.
-   The current system is primarily a development prototype and needs a
    formal benchmark for accuracy.
-   Streamlit UI, automated self-correction, result verification, and
    comprehensive evaluation are planned upgrades.
-   The exact project file layout and environment variable names should
    be synchronized with the repository before publishing.

## Roadmap

### Phase 1 --- Interactive development UI

-   Build Streamlit chat interface.
-   Show generated SQL and query results.
-   Add query history and sample questions.
-   Display validation and execution errors clearly.

### Phase 2 --- Stronger schema retrieval

-   Retrieve only relevant schema subgraphs.
-   Rank tables and columns by question relevance.
-   Include join paths and key constraints in the prompt.

### Phase 3 --- SQL reliability

-   Enforce read-only SQL policy.
-   Add table/column validation and query limits.
-   Detect risky aggregation and duplicate-join patterns.
-   Add controlled retry for correctable SQL errors.

### Phase 4 --- Business reasoning

-   Centralize metric definitions.
-   Identify metric grain and aggregation requirements.
-   Explain assumptions behind generated SQL.
-   Produce concise business summaries from result data.

### Phase 5 --- Evaluation

-   Create a benchmark of representative business questions.
-   Compare generated SQL with expected query behavior or expected
    results.
-   Measure execution success, result correctness, and business-rule
    adherence.
-   Track regressions when prompts or retrieval logic change.

### Phase 6 --- Advanced AI features

-   Query intent classification.
-   Follow-up questions using conversation context.
-   SQL explanation and visualization suggestions.
-   Optional query-result charting.
-   More advanced graph-based retrieval for multi-hop database
    questions.

## Learning Outcomes

This project demonstrates practical experience with:

-   LLM application development
-   Text-to-SQL systems
-   Relational database design and querying
-   Schema introspection and graph modeling
-   SQL parsing and validation
-   Prompt engineering and context preparation
-   Business metric definitions and analytical correctness
-   AI application architecture and iterative testing

## Contributing and Development Notes

The project is being developed incrementally. When adding a feature:

1.  Keep database credentials outside source code.
2.  Test generated SQL against the actual schema.
3.  Verify business definitions before trusting a result.
4.  Add representative questions to the evaluation set.
5.  Preserve working behavior before refactoring modules.

## Disclaimer

This is an educational and portfolio project using a development
booking-management database. Query results depend on the supplied
database contents and should not be interpreted as real-world business
data.


## Phase 1 — Database Intelligence & Metadata Catalog

The Phase 1 metadata pipeline discovers the connected database dynamically.
It does not require table names or foreign-key relationships to be entered
manually.

### Generated artifacts

Run the metadata builder:

```bash
python -m metadata.metadata_builder
```

It creates or refreshes:

- `outputs/database_metadata.json` — tables, columns, types, nullability,
  primary keys, foreign keys, indexes, unique constraints and row counts.
- `outputs/data_profile.json` — per-column null counts, null percentages
  and distinct counts.
- `outputs/database_schema.md` — a refreshed human-readable schema document.

Then rebuild the NetworkX graph from the discovered metadata:

```bash
python -m knowledge_graph.graph_builder
```

This refreshes `outputs/schema_graph.json` using the discovered tables and
foreign-key relationships instead of a manually maintained table list.

### Database configuration

Copy `.env.example` to `.env`, then set your own database and Gemini values.
Do not commit `.env` or place credentials directly in Python source files.

### Data profiling and privacy

Sample values are disabled by default. This avoids copying potentially
sensitive customer or business data into metadata artifacts. The profiler
can optionally include a small number of distinct sample values when
`PROFILE_INCLUDE_SAMPLE_VALUES=true` is explicitly configured. Review the
database's privacy requirements before enabling this option.

### Current scope and limitations

- The metadata builder requires a reachable database and a user with
  permission to read database metadata and table contents for row counts
  and profiling.
- Row counts and column profiles can take time on large tables.
- Table grain is not automatically inferred as a business fact in this
  phase. Primary keys and foreign-key structure are catalogued; semantic
  grain descriptions should be confirmed with business knowledge.
- The existing SQL generation, validation and execution pipeline remains
  in place. The metadata pipeline refreshes the schema and graph artifacts
  it already consumes.
