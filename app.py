
import streamlit as st
import pandas as pd

from sql_engine.copilot import run_copilot


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="SQL Knowledge Graph Copilot",
    page_icon="🧠",
    layout="wide"
)


# --------------------------------------------------
# CUSTOM STYLING
# --------------------------------------------------

st.markdown("""
<style>
    .main {
        background-color: #0e1117;
    }

    .block-container {
        padding-top: 2rem;
        max-width: 1200px;
    }

    div[data-testid="stChatMessage"] {
        border-radius: 12px;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("🧠 SQL Knowledge Graph Copilot")

st.caption(
    "Ask business questions in natural language. "
    "Gemini generates SQL, validates it, and retrieves "
    "actual results from MySQL."
)

st.divider()


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.title("⚙️ Copilot")

    st.success("Backend connected")

    st.markdown("### Architecture")

    st.markdown("""
    - Knowledge Graph
    - Context Builder
    - Gemini SQL Generator
    - SQL Validator
    - MySQL Executor
    """)

    st.divider()

    st.markdown("### Example questions")

    examples = [
        "Which business owner generated the highest revenue?",
        "Who are the top 5 customers based on total successful payments?",
        "Which business has the highest number of completed bookings?",
        "Which employees have completed the most bookings?",
        "Which businesses have the highest revenue?"
    ]

    for example in examples:
        if st.button(
            example,
            use_container_width=True
        ):
            st.session_state.pending_question = example

    st.divider()

    if st.button("Clear conversation", use_container_width=True):
        st.session_state.messages = []
        st.session_state.pending_question = None
        st.rerun()


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_question" not in st.session_state:
    st.session_state.pending_question = None


# --------------------------------------------------
# DISPLAY PREVIOUS CONVERSATION
# --------------------------------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message.get("sql"):
            with st.expander("View generated SQL"):
                st.code(message["sql"], language="sql")

        if message.get("columns") is not None:
            df = pd.DataFrame(
                message["rows"],
                columns=message["columns"]
            )

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                f"Rows returned: {message['row_count']}"
            )


# --------------------------------------------------
# CHAT INPUT
# --------------------------------------------------

question = st.chat_input(
    "Ask a business question about your database..."
)

if st.session_state.pending_question:
    question = st.session_state.pending_question
    st.session_state.pending_question = None


# --------------------------------------------------
# PROCESS USER QUESTION
# --------------------------------------------------

if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):

        with st.spinner(
            "Analyzing your question and generating SQL..."
        ):

            result = run_copilot(question)

        if result["success"]:

            st.success("Query executed successfully!")

            st.markdown("### Business question")
            st.write(question)

            st.markdown("### Generated SQL")

            with st.expander("View SQL query", expanded=True):
                st.code(
                    result["sql"],
                    language="sql"
                )

            st.markdown("### Query results")

            df = pd.DataFrame(
                result["rows"],
                columns=result["columns"]
            )

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    "Rows returned",
                    result["row_count"]
                )

            with col2:
                st.metric(
                    "Query status",
                    "Success"
                )

            if result.get("truncated"):
                st.warning(
                    "Results were limited to 500 rows."
                )

            st.session_state.messages.append({
                "role": "assistant",
                "content": "Query executed successfully.",
                "sql": result["sql"],
                "columns": result["columns"],
                "rows": result["rows"],
                "row_count": result["row_count"]
            })

        else:

            st.error("Query execution failed.")

            st.write(result["message"])

            st.session_state.messages.append({
                "role": "assistant",
                "content": f"Query failed: {result['message']}"
            })
