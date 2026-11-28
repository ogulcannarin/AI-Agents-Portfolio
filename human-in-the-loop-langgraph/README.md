# Human-in-the-Loop Agents with LangGraph

These notebooks show how a LangGraph agent can pause at a checkpoint for human approval, direction, or feedback before continuing or ending a workflow.

## Notebooks

- `LangGraph_HITL0.ipynb` introduces `StateGraph` and agent state. The agent prepares an email draft, asks the reviewer to enter `yes` or `no`, and uses a conditional edge to choose between the send step and `END`.
- `LangGraphHITL1.ipynb` integrates OpenAI's `gpt-4o-mini`. It generates a draft from a user-supplied topic, displays the text for review, and continues or stops based on the decision stored in state.

The examples use Python, LangGraph, LangChain, LangChain OpenAI, and Jupyter Notebook.

## Run

1. Open the notebooks in Jupyter or Google Colab.
2. Run the dependency cell, `!pip install langgraph langchain langchain-openai`.
3. Set `OPENAI_API_KEY` in the environment for the second notebook.
4. Run the cells in order and enter `yes` or `no` when asked for a decision.
