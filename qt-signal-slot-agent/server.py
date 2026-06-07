import os
import sys
import logging
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

# Load environment variables
load_dotenv()

# Setup logging
log_level_str = os.getenv("LOG_LEVEL", "INFO").upper()
log_level = getattr(logging, log_level_str, logging.INFO)

# Set up logging configuration
logging.basicConfig(
    level=log_level,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    stream=sys.stderr  # MCP servers must output logs to stderr so stdout is reserved for JSON-RPC
)
logger = logging.getLogger("qt_signal_slot_agent")

try:
    from services.llm import LLMService
    from tools.explain import explain_signal_slot_tool
    from tools.code_generator import generate_connection_code_tool
    from tools.debugger import debug_connection_error_tool
    from tools.examples import generate_custom_signal_example_tool
except ImportError as e:
    logger.critical(f"Failed to import local modules: {e}", exc_info=True)
    sys.exit(1)

# Initialize LLM Service
try:
    llm_service = LLMService()
except Exception as e:
    logger.critical(f"Failed to initialize LLMService: {e}", exc_info=True)
    sys.exit(1)

# Initialize FastMCP Server
# FastMCP automatically configures standard input/output transport for MCP communication
mcp = FastMCP("Qt Signal-Slot Expert Agent")

@mcp.tool()
def explain_signal_slot(query: str) -> str:
    """Explains Qt signal-slot concepts.
    
    Args:
        query: The topic or concept you want explained (e.g. 'What is Q_OBJECT?', 'Explain custom signals').
    """
    try:
        return explain_signal_slot_tool(query, llm_service)
    except Exception as e:
        logger.error(f"Error executing explain_signal_slot: {e}", exc_info=True)
        return f"Error: Failed to explain concept. Details: {e}"

@mcp.tool()
def generate_connection_code(
    sender_class: str,
    signal_name: str,
    receiver_class: str,
    slot_name: str
) -> str:
    """Generates C++ and Python connection code for connecting a signal to a slot.
    
    Args:
        sender_class: Class name of the emitter (e.g. 'QPushButton').
        signal_name: Name of the emitted signal (e.g. 'clicked').
        receiver_class: Class name of the listener (e.g. 'MainWindow').
        slot_name: Name of the slot handling the signal (e.g. 'onButtonClicked').
    """
    try:
        return generate_connection_code_tool(
            sender_class, signal_name, receiver_class, slot_name, llm_service
        )
    except Exception as e:
        logger.error(f"Error executing generate_connection_code: {e}", exc_info=True)
        return f"Error: Failed to generate connection code. Details: {e}"

@mcp.tool()
def debug_connection_error(error_message: str) -> str:
    """Analyzes a Qt signal-slot compiler error or runtime warning, and provides causes and fixes.
    
    Args:
        error_message: The compiler error or runtime warning (e.g. 'No matching member function for connect').
    """
    try:
        return debug_connection_error_tool(error_message, llm_service)
    except Exception as e:
        logger.error(f"Error executing debug_connection_error: {e}", exc_info=True)
        return f"Error: Failed to debug connection error. Details: {e}"

@mcp.tool()
def generate_custom_signal_example(description: str) -> str:
    """Generates a complete Qt class example declaring, emitting, and connecting a custom signal.
    
    Args:
        description: Description of the custom signal (e.g., 'emits a QString when data is received').
    """
    try:
        return generate_custom_signal_example_tool(description, llm_service)
    except Exception as e:
        logger.error(f"Error executing generate_custom_signal_example: {e}", exc_info=True)
        return f"Error: Failed to generate custom signal example. Details: {e}"

if __name__ == "__main__":
    logger.info("Starting FastMCP server 'Qt Signal-Slot Expert Agent'...")
    # runs FastMCP server using stdio transport by default
    mcp.run()
