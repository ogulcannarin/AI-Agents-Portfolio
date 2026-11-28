# 🤖 AI Agents Portfolio

This portfolio contains practical examples of AI agents that plan, use tools, and carry out multi-step tasks. The examples cover single-agent systems, multi-agent coordination, memory, retrieval, human approval, and integrations. They use LangChain, LangGraph, the Model Context Protocol (MCP), ReAct, and retrieval-augmented generation (RAG).

## Projects

| Project | Focus |
| --- | --- |
| [LangGraph Memory Agent](./1-LangGraph-Memory-Agent/) | SQLite-backed conversation state, PDF analysis, and web research with Tavily |
| [Multi-Agent Coding System](./2-Multi-Agent-System/) | Developer and tester agents collaborate in an actor–critic loop, with code review, refactoring, and Docker orchestration |
| [NEXUS Autonomous Enterprise](./3-NEXUS-Autonomous-Enterprise/) | A manager agent delegates research and analysis using structured Pydantic outputs |
| [Context-Aware RAG Assistant](./4-Context-Aware-RAG-Assistant/) | ChromaDB vector search grounds responses in the user's documents |
| AWS Multi-Agent News (planned) | A cloud-native design for real-time news collection and a PostgreSQL archive |
| [Mini Autonomous Agent](./6-AutoGen/) | A ReAct-style loop plans and uses tools such as DuckDuckGo Search |
| [MCP Examples](./Local_AI_Agents-MCP/) | Python examples exposing APIs and local data, including SQLite, to agents |
| [ReAct and Reflection Agent](./8-ReAct-Reflection/) | Self-review, error detection, and retries for tool-assisted answers |
| [Human-in-the-Loop Agent](./human-in-the-loop-langgraph/) | LangGraph notebooks that pause agent actions for human review |
| [Additional projects](./projects/) | Standalone agent examples, including CityExplorer AI |

## Technology

- **Orchestration and frameworks** — LangChain, LangGraph, FastAPI, FastMCP, and Flask
- **Models** — Google Gemini 2.0 and OpenAI GPT-4o and GPT-4o-mini
- **Storage** — ChromaDB, PostgreSQL, and SQLite
- **Tools** — Tavily AI, Beautiful Soup 4, and DuckDuckGo Search
- **Deployment** — Docker, Docker Compose, and planned AWS services
- **Languages** — Python 3.9+, with some JavaScript and HTML/CSS

## Getting started

1. Clone the repository.

   ```bash
   git clone https://github.com/ogulcannarin/AI-Agents-Portfolio.git
   cd AI-Agents-Portfolio
   ```

2. Open the directory of the example you want to run and follow its README. If it includes `requirements.txt`, run `pip install -r requirements.txt`. For a standalone script, install the dependencies listed by the example in a virtual environment.
3. Define any required API keys in a local `.env`, such as `OPENAI_API_KEY` or `GEMINI_API_KEY`.
4. Run the example's entry point, typically `python app.py` or `python main.py`.

## Contributing

Issues, tool ideas, and pull requests are welcome.

The portfolio describes its intended license as MIT.

**Oğulcan Narin** | [GitHub](https://github.com/ogulcannarin) | [LinkedIn](https://linkedin.com/in/ogulcannarin)
