# Weaviate MCP Inspector

> Inspect and explore your Weaviate vector database through conversational AI

[![Python 3.13+](https://img.shields.io/badge/python-3.13+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![MCP Compatible](https://img.shields.io/badge/MCP-Compatible-green.svg)](https://modelcontextprotocol.io/)

A Model Context Protocol (MCP) server that enables AI assistants like Claude to inspect, explore, and understand your Weaviate vector database through natural language conversations.

## 🏗️ Architecture

```
┌─────────────────────────┐
│   Claude / AI Client    │
│  (Natural Language UI)  │
└───────────┬─────────────┘
            │ MCP Protocol
            ▼
┌─────────────────────────┐
│ weaviate-mcp-inspector  │
│    (This Server)        │
└───────────┬─────────────┘
            │ Weaviate Python SDK
            ▼
┌─────────────────────────┐
│   Weaviate Database     │
│   (Vector Store)        │
└─────────────────────────┘
```

## ⚡ Quick Start (30 seconds)

**Already have Weaviate running on localhost:8080?**

```bash
# 1. Clone and install
git clone https://github.com/modifiededition/weaviate-mcp-inspector.git
cd weaviate-mcp-inspector
uv sync

# 2. Add to Claude Desktop config (see Usage section below)
# 3. Restart Claude Desktop
# 4. Start chatting with your database!
```

**Don't have Weaviate?** → Jump to [Prerequisites](#prerequisites) for quick Docker setup.

## 🎯 Why This Tool?

Working with vector databases can be complex. Instead of writing queries or navigating UIs, simply **ask questions in natural language**:

- "What collections do I have?"
- "Show me the schema for my Articles collection"
- "How many documents are in Products?"
- "What are the unique categories in my data?"

**Weaviate MCP Inspector** bridges the gap between you and your data, making database exploration as simple as having a conversation.

## ✨ Features

- 🔍 **9 Powerful Inspection Tools** - Comprehensive read-only access to your Weaviate instance
- 🛡️ **Safe & Read-Only** - Inspect without fear of modifying data
- 🤖 **AI-Powered** - Natural language interface through Claude or custom clients
- 🔌 **Easy Integration** - Works with Claude Desktop, Claude Code, or custom scripts
- ⚡ **Fast Setup** - Get running in minutes with `uv`
- 🎓 **Educational** - Includes example client script to learn MCP protocol

## 📋 Prerequisites

Before you begin, ensure you have:

1. **Python 3.13+** installed
2. **[uv](https://github.com/astral-sh/uv)** package manager
3. **A running Weaviate instance**

### Quick Weaviate Setup (Docker)

If you don't have Weaviate running, start it locally:

```bash
docker run -d \
  -p 8080:8080 \
  -e QUERY_DEFAULTS_LIMIT=100 \
  -e AUTHENTICATION_ANONYMOUS_ACCESS_ENABLED=true \
  -e PERSISTENCE_DATA_PATH=/var/lib/weaviate \
  semitechnologies/weaviate:latest
```

Verify it's running:
```bash
curl http://localhost:8080/v1/meta
```

## 🚀 Installation

```bash
# Clone the repository
git clone https://github.com/modifiededition/weaviate-mcp-inspector.git
cd weaviate-mcp-inspector

# Install dependencies with uv
uv sync
```

## 💡 Usage - Three Ways to Run

### 1️⃣ Claude Desktop (Recommended for Most Users)

Perfect for visual, interactive exploration with persistent conversations.

**Setup:**

1. Open your Claude Desktop config file:
   - **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
   - **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

2. Add the MCP server:

```json
{
  "mcpServers": {
    "weaviate": {
      "command": "uv",
      "args": [
        "--directory",
        "/absolute/path/to/weaviate-mcp-inspector",
        "run",
        "weaviate_server.py"
      ]
    }
  }
}
```

3. Restart Claude Desktop

4. Start chatting! Try:
   - "What collections are available in my Weaviate database?"
   - "Show me the schema for my Articles collection"
   - "How many objects are in the Products collection?"

---

### 2️⃣ Claude Code (For Developers)

Integrate Weaviate inspection into your terminal workflow.

```bash
claude mcp add --transport stdio weaviate -- uv run /absolute/path/to/weaviate_server.py
```

Now use Claude Code in your terminal with Weaviate inspection capabilities!

---

### 3️⃣ Custom Client Script (For Learning & Custom Integrations)

Run the included example client to see how MCP works or build your own integration.

**Note:** This is for educational purposes and custom integrations. It does not provide persistence like Claude Desktop/Code.

```bash
# Set your OpenAI API key (uses GPT-4)
export OPENAI_API_KEY="your-api-key-here"

# Run the interactive client
uv run mcp_client.py
```

**Example interaction:**
```
MCP Chatbot Started!
Type your queries or 'quit' to exit.

Query: List all my collections

Calling tool list_collections with args {}

You have 3 collections: Articles, Products, CustomerReviews

Query: How many articles do I have?

Calling tool count_objects with args {'collection_name': 'Articles'}

The Articles collection contains 1,247 objects.
```

## 🛠️ Available Tools

The MCP server exposes 9 inspection tools:

| Tool | Description | Example Use |
|------|-------------|-------------|
| `health_check()` | Check Weaviate connectivity and status | Verify your instance is running |
| `list_collections()` | List all collection names | Discover what data you have |
| `get_collection_schema(name)` | Get detailed schema configuration | Understand data structure |
| `count_objects(collection)` | Get total object count | Check collection size |
| `fetch_objects(collection, limit, offset)` | Retrieve objects with pagination | Browse your data |
| `get_object_by_id(collection, id)` | Fetch specific object by UUID | Inspect individual records |
| `filter_objects_by_property(collection, property, value)` | Find objects matching a property value | Search for specific items |
| `list_unique_property_values(collection, property)` | Get unique values for a property | Explore data distributions |

## 📖 Example Conversations

### Understanding Your Data

```
You: "What collections exist in my Weaviate instance?"

Claude: [calls list_collections()]
"You have 3 collections: Articles, Products, CustomerReviews"

You: "Show me the schema for Articles"

Claude: [calls get_collection_schema("Articles")]
"The Articles collection has 5 properties:
- title (text)
- content (text)
- author (text)
- published_date (date)
- category (text)

It uses text2vec-openai for vectorization with the 'text-embedding-ada-002' model."
```

### Debugging Data Issues

```
You: "How many products do I have?"

Claude: [calls count_objects("Products")]
"The Products collection contains 543 objects."

You: "What are all the unique categories?"

Claude: [calls list_unique_property_values("Products", "category")]
"There are 8 unique categories: Electronics, Clothing, Books, Home & Garden, 
Sports, Toys, Food, and Health & Beauty."

You: "Show me 5 products from the Electronics category"

Claude: [calls filter_objects_by_property("Products", "category", "Electronics", limit=5)]
[Shows 5 product objects with all their properties]
```

### Exploring Object Details

```
You: "Get me the object with ID abc-123-def"

Claude: [calls get_object_by_id("Articles", "abc-123-def")]
"Here's the article:
- Title: 'Introduction to Vector Databases'
- Author: 'Jane Smith'
- Published: 2024-01-15
- Category: 'Technology'
- Content: [full content...]"
```

## ⚙️ Configuration

### Custom Weaviate Connection

By default, the server connects to `http://localhost:8080`. To use a different instance, modify `weaviate_server.py`:

```python
# For cloud/remote Weaviate
client = weaviate.Client(
    url="https://your-cluster.weaviate.network",
    auth_client_secret=weaviate.AuthApiKey(api_key="your-api-key"),
)

# For custom local setup
client = weaviate.Client(
    url="http://your-host:8080",
)
```

### Environment Variables (for mcp_client.py)

```bash
export OPENAI_API_KEY="your-openai-api-key"  # Required for custom client
```

## 🔧 Troubleshooting

### "Connection refused" or "Weaviate not reachable"

**Problem:** Can't connect to Weaviate

**Solutions:**
- Verify Weaviate is running: `curl http://localhost:8080/v1/meta`
- Check if Docker container is up: `docker ps`
- Ensure correct URL in `weaviate_server.py`

### Claude Desktop not showing tools

**Problem:** MCP server not loading in Claude Desktop

**Solutions:**
- Verify the path in `claude_desktop_config.json` is absolute (not relative)
- Restart Claude Desktop after config changes
- Check Claude Desktop logs for errors (Help → View Logs)

### uv command not found

**Problem:** `uv` is not installed

**Solution:**
```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

## 🙏 Acknowledgments

This project is built on the shoulders of giants:

- **[Anthropic](https://www.anthropic.com/)** for creating the [Model Context Protocol (MCP)](https://modelcontextprotocol.io/)
- **[Weaviate](https://weaviate.io/)** for the powerful vector database and excellent Python SDK
- **[FastMCP](https://github.com/jlowin/fastmcp)** for making MCP server development simple and elegant

Special thanks to the open source community for making tools like this possible.

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details.

## 👨‍💻 Author

Built with ❤️ by **Ashish Goyal**

- 🐙 GitHub: [@modifiededition](https://github.com/modifiededition)
- 💼 LinkedIn: [Ashish Goyal](https://www.linkedin.com/in/ashish-goyal-00/)
- 🐦 X/Twitter: [@modifiededition](https://twitter.com/modifiededition)

Questions? Feedback? Feel free to reach out or [open an issue](https://github.com/modifiededition/weaviate-mcp-inspector/issues)!

---

**⭐ If you find this tool useful, please consider giving it a star on GitHub!**