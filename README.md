# Qt Signal-Slot Expert Agent MCP Server

A production-quality Model Context Protocol (MCP) server built with Python to help Qt developers understand, generate, debug, and implement Qt's signals and slots mechanism in both C++ and Python (PySide/PyQt).

## Features & Tools

The server implements the following MCP tools:

1. **`explain_signal_slot`**
   - **Input**: `query` (string)
   - **Behavior**: Uses the LLM to explain signals, slots, macro declarations (like `Q_OBJECT`), build tool behaviors (like the Meta-Object Compiler/`moc`), and general architecture.
   
2. **`generate_connection_code`**
   - **Input**: `sender_class` (string), `signal_name` (string), `receiver_class` (string), `slot_name` (string)
   - **Behavior**: Generates modern C++ (Qt5/Qt6 pointer-to-member-function) and Python (PySide6/PyQt6) syntax for connecting the signal to the slot, and provides a line-by-line explanation.

3. **`debug_connection_error`**
   - **Input**: `error_message` (string)
   - **Behavior**: Diagnoses common compiler errors (e.g. `undefined reference to vtable`, `No matching member function for connect`) or runtime warnings, details the root causes, and outputs corrected code blocks.

4. **`generate_custom_signal_example`**
   - **Input**: `description` (string)
   - **Behavior**: Creates fully-implemented C++ (header and source structure) and Python (PySide6) classes declaring, emitting, and connecting custom signals based on the provided description.

---

## Tech Stack

* **Language**: Python 3.11+
* **Framework**: Model Context Protocol (MCP) Python SDK (`fastmcp` implementation)
* **LLM APIs Supported**:
  * **OpenAI API** (using `openai` library)
  * **Gemini API** (using new `google-genai` or legacy `google-generativeai` libraries)
* **Configuration**: `python-dotenv` for loading environment variables

---

## Installation & Setup

### Prerequisites

Ensure you have Python 3.11+ installed.

### 1. Clone or Copy the Project
Ensure the project structure matches:
```text
qt-signal-slot-agent/
├── server.py
├── client.py
├── services/
│   └── llm.py
├── tools/
│   ├── explain.py
│   ├── code_generator.py
│   ├── debugger.py
│   └── examples.py
├── .env.example
├── requirements.txt
└── README.md
```

### 2. Install Dependencies
Install all the required python dependencies using pip:
```bash
pip install -r requirements.txt
```

### 3. Environment Configuration
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```

Open `.env` and fill in the credentials:
```ini
# Configures the provider: openai or gemini (if blank, it auto-detects based on keys)
LLM_PROVIDER=openai

# OpenAI settings
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4o-mini

# Gemini settings
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-2.5-flash

# Logging
LOG_LEVEL=INFO
```

---

## How to Run

### 1. Interactive Command-Line Client (No Subscription Required)
If you do not have a paid Claude subscription or want to interact with the agent locally inside your terminal without installing Node/npm dependencies, run the interactive client:
```bash
python client.py
```
This utility will automatically connect to your server, list all available tools, prompt you for the required arguments, and print the live LLM outputs directly to your terminal.

### 2. Raw JSON-RPC Server
You can test launching the server directly to verify imports and initialization. Logs will output to `stderr` and the server will listen on `stdin` for JSON-RPC messages.
```bash
python server.py
```

### Claude Desktop Configuration

To use this server with Claude Desktop (or other MCP-compatible clients), edit your MCP configuration file (typically located at `%APPDATA%\Claude\claude_desktop_config.json` on Windows):

```json
{
  "mcpServers": {
    "qt-signal-slot-agent": {
      "command": "python",
      "args": [
        "f:/Drive I/CCtech_Documents/MCP/MCP_Ot/qt-signal-slot-agent/server.py"
      ],
      "env": {
        "OPENAI_API_KEY": "your-openai-api-key",
        "GEMINI_API_KEY": "your-gemini-api-key",
        "LLM_PROVIDER": "openai"
      }
    }
  }
}
```
> [!NOTE]
> Make sure `python` is in your system PATH, and absolute paths use forward slashes.

---

## Example Prompts for Testing

Once configured in Claude, you can use prompts like:

1. **For `explain_signal_slot`**:
   > "Explain the purpose of the Q_OBJECT macro and how the moc uses it."
   > "What is a custom slot and how does it differ from a standard method?"

2. **For `generate_connection_code`**:
   > "How do I connect a QPushButton's clicked signal to a MainWindow's handleClose slot?"

3. **For `debug_connection_error`**:
   > "Why am I getting 'QObject::connect: No such slot' at runtime?"
   > "Fix the error: 'undefined reference to vtable for MyCustomWidget'"

4. **For `generate_custom_signal_example`**:
   > "Create a custom signal that sends a struct representing temperature and humidity data."
