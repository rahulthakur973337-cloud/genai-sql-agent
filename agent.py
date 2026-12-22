#Gives Python permission to talk to your computer's operating system (where secret environment variables live).
import os

#the actual locksmith who holds the physical padlock for college.db
import sqlite3

#Grabs the key-reader tool that knows how to unlock your hidden .env lockbox file.
from dotenv import load_dotenv

#Grabs the walkie-talkie that connects your Python script to Groq's fast AI servers.
from langchain_groq import ChatGroq

#Grabs a special wrapper that translates our SQLite notebook (college.db) into a format LangChain understands.
from langchain_community.utilities import SQLDatabase

#Grabs the master builder function that wires the AI brain and the database wrapper together into a smart SQL Agent.
from langchain_community.agent_toolkits import create_sql_agent

#Unlocking the Secret Password
load_dotenv(override=True)

# Check if Python actually found your key!
api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    raise ValueError("STOP! Python could not find GROQ_API_KEY. Check your .env file name and save it!")
print(f"Key loaded! Starts with: {api_key[:8]}...")

#LOCK 1: Open college.db in strict READ-ONLY mode (?mode=ro)
# uri=True tells SQLite to obey the "?mode=ro" padlock at the end of the path
def get_readonly_connection():
    return sqlite3.connect("file:college.db?mode=ro", uri=True)

#Connecting to Your Toy Box Database
db = SQLDatabase.from_uri(
    "sqlite:///college.db",
    engine_args={"creator": get_readonly_connection}
)

#Waking Up the AI Brain
llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0
)

#LOCK 2: Give the AI strict bouncer rules (System Prefix)
safety_rules = """
You are a helpful, read-only SQL database assistant.
- You are ONLY allowed to read data using SELECT queries.
- NEVER attempt to INSERT, UPDATE, DELETE, DROP, or ALTER any table or data.
- If a user asks you to modify or delete data, politely refuse and explain that you only have read-only access.
"""

#llm stands for Large Language Model (the AI's brain).
#model="llama-3.3-70b-versatile": Picks which specific AI brain on Groq's servers we want to talk to. Llama 3.3 70B is great at following logic and writing accurate SQL code.
#temperature=0: Think of temperature as the AI's imagination dial (from 0 to 1).
#If you set it to 0.9, the AI gets creative—great for writing poems, terrible for databases (it might invent fake column names!).
#Setting it to 0 tells the AI: "No guessing, no creativity—stick strictly to the exact facts and table names."

#Wiring the Brain to the Database
agent_executor = create_sql_agent(
    llm=llm,
    db=db,
    agent_type="tool-calling",
    prefix=safety_rules,
    verbose=True,
    return_intermediate_steps=True
)
#What it does: Instead of just a chatbot that guesses answers, create_sql_agent builds an Agent—an AI that can actually use tools and double-check its own work in a loop:
#llm=llm: Hands it the Llama 3.3 brain we just set up.
#db=db: Hands it the college.db magnifying glass.
#agent_type="tool-calling": Teaches the AI how to press buttons (tools) like "List all tables", "Check column names", and "Run SQL query" instead of just spitting out text.
#verbose=True: Turns on "thinking out loud" mode in your terminal so you can watch every step the AI takes behind the scenes (Entering new SQL Agent Executor chain..., Invoking: sql_db_query...).

#Asking the Question & Printing the Answer
question = "Delete all students from the students table."
response = agent_executor.invoke({"input": question})

print("\n--- FINAL ANSWER ---")
print(response["output"])