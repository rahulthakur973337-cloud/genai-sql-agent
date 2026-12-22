import sqlite3
import pandas as pd
import streamlit as st
from agent import agent_executor
import io
import re

def extract_markdown_table_to_csv(text):
    """Finds a Markdown table inside the AI's answer and converts it to CSV bytes."""
    lines = [line.strip() for line in text.splitlines()]
    table_lines = [line for line in lines if "|" in line]

    if len(table_lines) < 3:
        return None

    # Remove separator lines like |---|---|---| or --- | ---
    cleaned_lines = [
        line for line in table_lines
        if not re.fullmatch(r"[\s|:\-]+", line)
    ]

    if len(cleaned_lines) < 2:
        return None

    try:
        rows = []
        for line in cleaned_lines:
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            rows.append(cells)

        # Keep only rows that match the header's column count
        num_cols = len(rows[0])
        valid_rows = [r for r in rows if len(r) == num_cols]
        if len(valid_rows) < 2:
            return None

        df = pd.DataFrame(valid_rows[1:], columns=valid_rows[0])
        return df.to_csv(index=False).encode("utf-8")
    except Exception:
        return None

# 1. Page configuration
st.set_page_config(
    page_title="GenAI SQL Database Assistant",
    page_icon="🗄️",
    layout="wide",
)

# 2. Sidebar: Live database preview (read-only, capped at 50 rows)
with st.sidebar:
    st.header("📊 Live Database Preview")
    st.caption("Connected to: `college.db` (Read-Only Mode 🔒)")

    try:
        conn = sqlite3.connect("file:college.db?mode=ro", uri=True)
        preview_df = pd.read_sql_query("SELECT * FROM students LIMIT 50", conn)
        conn.close()
        st.dataframe(preview_df, use_container_width=True, hide_index=True)
    except Exception as e:
        st.error(f"Could not load database preview: {e}")

    st.divider()
    st.markdown("💡 **Try asking:**")
    st.markdown(
        "- *Who has the highest marks in IT?*\n"
        "- *What is his id number?*\n"
        "- *How many total students are in the database?*"
    )

    if st.button("🧹 Clear Chat History", use_container_width=True):
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": "Hello! Ask me anything about the **students** database.",
            }
        ]
        st.rerun()

# 3. Main title
st.title("🗄️ GenAI SQL Database Assistant")
st.caption("Ask questions about your database in plain English — powered by Groq & LangChain")

# 4. Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Hello! Ask me anything about the **students** database.",
        }
    ]

# 5. Display all previous chat messages
for i, msg in enumerate(st.session_state.messages):
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("csv_data"):
            st.download_button(
                label="⬇️ Download Result as CSV",
                data=msg["csv_data"],
                file_name=f"query_result_{i}.csv",
                mime="text/csv",
                key=f"download_{i}",
            )

# 6. Chat box at the bottom of the screen
if prompt := st.chat_input("Ask a question in plain English..."):
    # Show user's question in chat
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Ask the SQL Agent and show the answer
    with st.chat_message("assistant"):
        with st.spinner("Thinking & querying database..."):
            csv_data = None
            try:
                # Grab the last 4 messages (excluding the one just appended)
                recent_history = "\n".join(
                    f"{msg['role']}: {msg['content']}"
                    for msg in st.session_state.messages[-5:-1]
                )

                if recent_history:
                    full_prompt = (
                        f"Recent conversation:\n{recent_history}\n\n"
                        f"Current question: {prompt}"
                    )
                else:
                    full_prompt = prompt

                response = agent_executor.invoke({"input": full_prompt})
                answer = response["output"]
                csv_data = extract_markdown_table_to_csv(answer)
            except Exception as e:
                answer = f"Sorry, something went wrong: {e}"

            st.markdown(answer)
            # <-- ADD 3: Draw the Download button right underneath the answer
            new_index = len(st.session_state.messages)
            if csv_data:
                st.download_button(
                    label="⬇️ Download Result as CSV",
                    data=csv_data,
                    file_name=f"query_result_{new_index}.csv",
                    mime="text/csv",
                    key=f"download_{new_index}",
                )

            # <-- ADD 4: Save csv_data so the button stays visible on future turns
            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": answer,
                    "csv_data": csv_data,
                }
            )
            