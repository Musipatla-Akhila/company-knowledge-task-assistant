# Company Knowledge & Task Assistant

Beginner-friendly portfolio project demonstrating Generative AI, LangChain, RAG, tool use / Agentic AI, and LangGraph.

## Requirements
- **Python 3.14.7 (64-bit)** for the environment described in this project. Python 3.14.7 has since been superseded by later 3.14 maintenance releases; this project targets the 3.14 series.
- Google AI Studio API key
- Internet access for package installation and Gemini API calls

## Windows setup (PowerShell)
Open PowerShell in this project folder. First verify Python 3.14 is installed:

```powershell
py -3.14 --version
```

Create a fresh virtual environment with Python 3.14:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python --version
python -m pip install --upgrade pip setuptools wheel
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

The Python check should show `Python 3.14.7` if that exact patch release is installed. The Windows Python launcher selects the installed 3.14 interpreter; it does not guarantee the patch number.

Open `.env` and replace the placeholder with your Google AI Studio API key. Get a key at:
https://aistudio.google.com/apikey

If PowerShell blocks activation, you can skip activation and call the environment's Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

## Run

```powershell
python -m streamlit run app.py
```

The first run creates the local ChromaDB index from the sample documents. When you edit or add `.txt` files in `documents/`, click **Re-index documents** in the sidebar.

## Test questions
- How many casual leaves do employees get?
- What is the work-from-home policy?
- How many sick leaves are available?
- I have 12 leaves and used 5. How many remain?
- What is the casual leave policy and how many remain if I use 3?
- How many public holidays does the company provide?

## Concepts shown
- Generative AI / LLM: Gemini generates natural-language responses.
- LangChain: model integration, document objects, splitting, embeddings, retrieval and tools.
- RAG: document loading, chunking, embedding, ChromaDB and semantic retrieval.
- Agentic AI: LLM classifies the user's request and selects a tool/retrieval path.
- LangGraph: StateGraph, nodes, edges, state and conditional routing.
- Streamlit: chatbot user interface.

## Troubleshooting
- If `pip` cannot find a compatible wheel, update pip and retry: `python -m pip install --upgrade pip`.
- If Windows displays **“An Application Control policy has blocked this file”** for a compiled dependency such as `xxhash`, changing Python versions or reinstalling the package may not fix the policy. Ask your device administrator to review/allow the trusted package. Do not disable Windows security controls.
- If installation fails, copy the complete first error and the final pip error lines when asking for help.

## Important limitations
This is a learning demo, not a production HR system. The policies are fictional. It has no authentication, employee-specific leave records, approval workflow or role-based access control. RAG reduces unsupported answers but does not guarantee correctness. Verify outputs before relying on them. Do not upload confidential company or employee information to external AI services without permission.

## Interview explanation
“I built a Company Knowledge and Task Assistant. It uses RAG to retrieve relevant company policy text from a ChromaDB vector store. LangChain handles document processing, embeddings, retrieval, model integration and tools. The LLM classifies the user's request and selects a retrieval or calculator path. LangGraph controls the workflow using nodes, edges, state and conditional routing. Streamlit provides the chat interface.”

Only claim features you have personally run and tested.
