# 🤖 Semantic Kernel Multi-Agent Orchestration

Figma design-to-code agent built on Semantic Kernel — extracts design tokens
(text, colors, layout) from Figma via a custom MCP server and generates
JSX-ready code. Supports multi-provider LLM routing and modular prompt templates.

![Version](https://img.shields.io/badge/version-0.1.0-blue)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-brightgreen)
![License](https://img.shields.io/badge/license-MIT-green)

![Semantic Kernel](https://img.shields.io/badge/Semantic%20Kernel-1.35.0-purple)
![FastAPI](https://img.shields.io/badge/FastAPI-0.116.1-009688)
![MCP](https://img.shields.io/badge/MCP-1.12.3-orange)
![OpenAI](https://img.shields.io/badge/OpenAI-1.98.0-412991)
![Google GenAI](https://img.shields.io/badge/Google%20GenAI-0.8.5-4285F4)
![Ollama](https://img.shields.io/badge/Ollama-0.5.1-black)

> ⭐ If you find this project useful, please consider giving it a star! ⭐

---

## Overview

Semantic Kernel Multi-Agent Orchestration is a modular, production-ready framework
for building AI agents that convert Figma designs into code. Built on
[Microsoft Semantic Kernel](https://github.com/microsoft/semantic-kernel) and powered
by the [Model Context Protocol (MCP)](https://modelcontextprotocol.io/), it connects
to Figma's API to extract design tokens and generate JSX — with flexible model
routing through a built-in LLM factory supporting Azure OpenAI, OpenAI, Ollama,
Google Gemini, and HuggingFace.

### Key Capabilities

| Capability | Description |
|---|---|
| **Figma MCP Integration** | Extracts design tokens (text, colors, layout) from Figma files via a custom MCP server and converts them to JSX-ready data |
| **Multi-Provider LLM Routing** | Swap underlying LLMs (Azure OpenAI, OpenAI, Ollama, Gemini, HuggingFace) without changing agent code |
| **Prompt Engineering** | Modular prompt factory supporting `.txt` and `.docx` templates with layered composition (Base → Business → Knowledge) |
| **Multi-Agent Orchestration** | FastAPI-based group chat orchestration with custom agent selection, termination, and response callbacks |
| **Session Isolation** | Each workflow run uses in-memory sessions with isolated state — no cross-session bleed |

---

## Architecture

```
  ┌────────────────────────────────────────────────────────┐
  │                   FigmaAgent                           │
  │          (Semantic Kernel + LLM Factory)               │
  │                                                        │
  │  ┌──────────────┐       SSE        ┌────────────────┐  │
  │  │  LLM Agent   │ ◄──────────────► │  Figma MCP     │  │
  │  │  (Azure /    │                  │  Server        │  │
  │  │   OpenAI /   │                  │  (:9001)       │  │
  │  │   Ollama /   │                  │                │  │
  │  │   Gemini)    │                  └───────┬────────┘  │
  │  └──────────────┘                          │           │
  │                                            │           │
  │  ┌──────────────┐                  ┌───────▼────────┐  │
  │  │ PromptFactory│                  │  Figma API     │  │
  │  │ (.txt/.docx) │                  │  (figma.com)   │  │
  │  └──────────────┘                  └────────────────┘  │
  └────────────────────────────────────────────────────────┘
```

### Design Principles

- **Zero model lock-in** — `AgentLLMFactory` routes to any provider (Azure, OpenAI, Ollama, Gemini, HuggingFace); swap models with a single config change.
- **MCP-first tooling** — Figma capabilities are exposed as an MCP server, keeping the agent decoupled from tool implementations.
- **Prompt modularity** — prompts are loaded from files (`.txt` / `.docx`), not hardcoded, enabling non-developer editing and version control.
- **Stateless transport** — MCP server uses SSE over HTTP, compatible with proxies, load balancers, and containers.

---

## Prerequisites

| Requirement | Details |
|---|---|
| **Python** | 3.11 or higher |
| **pip / uv** | Latest version recommended |
| **Figma API Key** | Required for Figma MCP server integration |
| **LLM Provider Key** | e.g., Azure OpenAI key, OpenAI key, Gemini key, or HuggingFace token |

---

## Quick Start

### 1. Clone & set up the environment

```bash
git clone <repository-url>
cd figma_agent
```

```bash
# Create and activate a virtual environment
python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux / macOS
source .venv/bin/activate

# Install dependencies
pip install -e .
```

### 2. Configure environment variables

Create a `.env` file in the project root:

```bash
# ─── Environment ───
ENVIRONMENT=local

# ─── LLM Configuration ───
AGENT_LLM_MODEL=azure-gpt-4o
LLM_CONFIG_FILE=config/llm_config.json

# ─── Azure OpenAI ───
AZURE_GPT_4O_API_KEY=your_azure_api_key

# ─── OpenAI ───
OPENAI_API_KEY=your_openai_api_key

# ─── Google Gemini ───
GEMINI_API_KEY=your_gemini_api_key

# ─── Figma ───
FIGMA_API_KEY=your_figma_api_key

# ─── HuggingFace ───
HUGGING_API_KEY=your_hf_token

# ─── Plugin Configuration ───
PLUGINS_CONFIG_FILE=config/plugin_config.json

# ─── Logging ───
LOGGING_LEVEL=DEBUG
LOGGING_FOLDER_PATH=./agent_verse/figma_agent/logs
LOGGING_FILE_NAME=agent.log
```

### 3. Start the Figma MCP Server

```bash
python agent_plugins_verse/agent_plugin_figma/server.py
```

```
🚀 Figma Design MCP running at http://0.0.0.0:9001/mcp
```

### 4. Run the Figma Agent

In a separate terminal:

```bash
python agent_verse/figma_agent/agent.py
```

The agent starts an interactive session:

```
Initializing [🤖] figma_agent
Enter something (type 'q' or 'quit' to exit):
>
```

Provide a Figma file key and node ID to extract design tokens and generate JSX.

### 5. Run the Multi-Agent Orchestrator (optional)

For group chat orchestration via FastAPI:

```bash
python process_specific_agent.py
```

Or launch the FastAPI server:

```bash
uvicorn process_specific_agent:app --reload
```

---

## Agent Reference

| Agent | LLM Provider | Tools | Description |
|---|---|---|---|
| **FigmaAgent** | Configurable via `llm_config.json` | Figma MCP Toolset (SSE) | Extracts design tokens from Figma and generates JSX code |

The agent uses Semantic Kernel's `ChatHistoryAgentThread` for session management and connects
to the Figma MCP server over SSE via `MCPSsePlugin` for design data extraction.

---

## MCP Tools Reference

The Figma MCP server (`agent_plugins_verse/agent_plugin_figma/server.py`) exposes 4 tools via SSE. All accept and return JSON.

| Tool | Description |
|---|---|
| `get_page_structure` | Returns pages and top-level frames from a Figma file |
| `get_hero_section` | Extracts JSX-ready hero section data (texts, background, layout) |
| `get_text_blocks` | Returns all text nodes with name, content, and fontSize |
| `get_colors` | Returns all solid fill colors used in a node tree |

### `get_page_structure`

Returns the page hierarchy and top-level frames for a given Figma file.

```
Parameters:
  file_key  (string, required)  — The Figma file key from the URL.
```

### `get_hero_section`

Extracts hero section data structured for direct JSX rendering — titles,
subtitles, descriptions, background colors, and layout properties.

```
Parameters:
  file_key  (string, required)  — The Figma file key.
  node_id   (string, required)  — The target node ID.
```

### `get_text_blocks`

Walks the node tree and returns every text node with its name, character
content, and font size.

```
Parameters:
  file_key  (string, required)  — The Figma file key.
  node_id   (string, required)  — The target node ID.
```

### `get_colors`

Collects all solid fill colors used across the node tree, returned as RGB
values.

```
Parameters:
  file_key  (string, required)  — The Figma file key.
  node_id   (string, required)  — The target node ID.
```

---

## Prompt System

The `PromptFactory` loads and composes agent prompts from modular template files:

```
prompt_library/
├── SystemBasePrompt.txt         # Core agent behavior and tool usage rules
├── SystemBusinessPrompt.txt     # Business-specific instructions (extensible)
└── SystemKnowledgePrompt.txt    # Domain knowledge context (extensible)
```

Prompts support both `.txt` and `.docx` formats. The factory concatenates all templates
in order (Base → Business → Knowledge) into a single instruction string, enabling
non-developers to edit prompts without touching code.

---

## Project Structure

```
figma_agent/
├── process_specific_agent.py        # FastAPI multi-agent orchestrator
├── pyproject.toml                   # Project metadata & dependencies
├── requirements.txt                 # Pinned Python dependencies
├── .env                             # Environment configuration (create this)
│
├── agent_verse/                     # Agent implementations
│   ├── __init__.py
│   └── figma_agent/
│       ├── agent.py                 # Figma agent with MCP toolset
│       ├── logs/                    # Timestamped agent execution logs
│       └── prompt/
│           ├── prompt_factory.py    # Loads prompts from .txt / .docx files
│           └── prompt_library/
│               ├── SystemBasePrompt.txt
│               ├── SystemBusinessPrompt.txt
│               └── SystemKnowledgePrompt.txt
│
├── agent_plugins_verse/             # MCP server plugins
│   ├── __init__.py
│   └── agent_plugin_figma/
│       └── server.py                # FastMCP server exposing Figma design tools
│
├── ai_model/                        # LLM provider management
│   ├── __init__.py
│   └── agent_llm_factory.py         # Factory for Azure, OpenAI, Ollama, Gemini, HF
│
├── config/                          # Configuration management
│   ├── __init__.py
│   ├── credential_manager.py        # Environment-based credential loading
│   ├── llm_config.json              # LLM provider configurations
│   └── plugin_config.json           # Plugin (MCP server) configurations
│
└── utils/                           # Shared utilities
    ├── __init__.py
    ├── logger.py                    # TimedRotatingFileHandler-based logging
    └── metrics.py                   # Token usage extraction and reporting
```

---

## Configuration Reference

All settings are configurable via environment variables or a `.env` file.

### Environment Variables

| Variable | Default | Description |
|---|---|---|
| `ENVIRONMENT` | — | Runtime environment (`local` supported) |
| `AGENT_LLM_MODEL` | — | Key into `llm_config.json` (e.g., `azure-gpt-4o`, `gemini`, `openai-gpt-4o`) |
| `LLM_CONFIG_FILE` | — | Path to LLM configuration JSON file |
| `AZURE_GPT_4O_API_KEY` | — | Azure OpenAI API key |
| `OPENAI_API_KEY` | — | OpenAI API key |
| `GEMINI_API_KEY` | — | Google Gemini API key |
| `FIGMA_API_KEY` | — | Figma personal access token |
| `HUGGING_API_KEY` | — | HuggingFace Hub token |
| `PLUGINS_CONFIG_FILE` | — | Path to plugin configuration JSON file |
| `LOGGING_LEVEL` | `INFO` | Logging level (DEBUG, INFO, WARNING, ERROR) |
| `LOGGING_FOLDER_PATH` | `./logs` | Directory for log files |
| `LOGGING_FILE_NAME` | `application.log` | Log file name |

### LLM Providers

Configured in `config/llm_config.json`. Supported providers:

| Provider Key | API Type | Model | Description |
|---|---|---|---|
| `azure-gpt-4o` | `azure` | gpt-4o | Azure OpenAI GPT-4o |
| `azure-o3-mini` | `azure` | gpt-o3-mini | Azure OpenAI O3 Mini |
| `openai-gpt-4o` | `openai` | gpt-4o | OpenAI GPT-4o |
| `gemini` | `gemini` | gemini-1.5-pro | Google Gemini |
| `huggingface` | `hf` | Mistral-7B-Instruct | HuggingFace model |
| `on-prem-multi-model` | `ollama` | llama3.2-vision | On-premise Ollama |
| `on-prem-language-model` | `ollama` | llama3.1:8b | On-premise Ollama |

### Figma MCP Server

| Setting | Value | Description |
|---|---|---|
| Server Name | `Figma Design MCP` | Display name |
| Host | `0.0.0.0` | Bind address |
| Port | `9001` | Listening port |
| Transport | `SSE` | MCP transport protocol |

---

## Connecting from Agent Frameworks

The Figma MCP server works with any MCP-compatible client. Here are quick-start
snippets:

### Semantic Kernel (this project)

```python
from semantic_kernel.connectors.mcp import MCPSsePlugin

plugin = MCPSsePlugin(name="figma", url="http://localhost:9001/sse")
kernel.add_plugin(plugin)
```

### Google ADK

```python
from google.adk.tools.mcp_tool.mcp_toolset import McpToolset, SseConnectionParams

figma_toolset = McpToolset(
    connection_params=SseConnectionParams(url="http://localhost:9001/sse")
)

agent = Agent(
    name="FigmaAgent",
    model=LiteLlm(model="groq/llama-3.1-8b-instant"),
    tools=[figma_toolset],
)
```

### LangGraph / LangChain

```python
from langchain_mcp_adapters.client import MultiServerMCPClient

async with MultiServerMCPClient({
    "figma": {
        "url": "http://localhost:9001/sse",
        "transport": "sse",
    }
}) as client:
    tools = client.get_tools()
```

---

## Dependencies

| Package | Version | Purpose |
|---|---|---|
| `semantic-kernel` | `1.35.0` | Microsoft Semantic Kernel — agent primitives, chat completion, MCP integration |
| `mcp` | `1.12.3` | Model Context Protocol server framework (FastMCP) |
| `fastapi` | `0.116.1` | FastAPI for multi-agent HTTP orchestration |
| `python-docx` | `1.2.0` | DOCX prompt template loading |
| `python-dotenv` | `1.1.1` | Environment variable management |
| `openai` | `1.98.0` | OpenAI client SDK |
| `google-generativeai` | `0.8.5` | Google Gemini client SDK |
| `ollama` | `0.5.1` | Ollama client for on-premise LLMs |

---

## Security

- **No credentials in code** — all secrets loaded from `.env` via `python-dotenv` and `credential_manager.py`.
- **Session isolation** — each workflow run uses in-memory sessions with isolated state.
- **MCP transport** — stateless SSE over HTTP, compatible with reverse proxies and firewalls.
- **Model decoupling** — `AgentLLMFactory` routes to providers; API keys never leave the server.
- **Credential validation** — all required keys are validated at startup via `validate_all_keys()`.

---

## Monitoring & Debugging

### Logs

- Agent logs: `agent_verse/figma_agent/logs/`
- Logs rotate daily with **30-day retention** via `TimedRotatingFileHandler`
- Log level configurable via `LOGGING_LEVEL` environment variable

### Token Metrics

- Real-time token usage tracking (prompt, completion, total) per agent response
- Cumulative token tracking across multi-agent group chat sessions
- Metrics reported via `utils/metrics.py`

---

## License

MIT License — see [LICENSE](LICENSE) for details.
