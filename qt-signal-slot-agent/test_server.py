import sys
import os
import logging

# Set PYTHONPATH to the current directory to enable imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv
load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("test_server")

try:
    from services.llm import LLMService
    from tools.explain import explain_signal_slot_tool
    from tools.code_generator import generate_connection_code_tool
    from tools.debugger import debug_connection_error_tool
    from tools.examples import generate_custom_signal_example_tool
except ImportError as e:
    logger.error(f"Local modules import failed: {e}")
    sys.exit(1)

def test_imports():
    logger.info("Testing imports...")
    try:
        import mcp
        import openai
        import dotenv
        logger.info("Successfully imported third-party libraries (mcp, openai, dotenv).")
    except ImportError as e:
        logger.error(f"Import error for dependencies: {e}")
        sys.exit(1)

def test_llm_service():
    logger.info("Testing LLMService initialization...")
    try:
        service = LLMService()
        logger.info(f"LLMService initialized. Provider: {service.provider}")
        return service
    except Exception as e:
        logger.error(f"Failed to initialize LLMService: {e}")
        return None

def test_tools(service: LLMService):
    logger.info("Testing tool execution...")
    
    # 1. explain_signal_slot
    logger.info("Running explain_signal_slot...")
    explain_res = explain_signal_slot_tool("What is the Q_OBJECT macro?", service)
    print("\n--- EXPLAIN RESULT ---")
    print(explain_res[:300] + "...\n")
    
    # 2. generate_connection_code
    logger.info("Running generate_connection_code...")
    conn_res = generate_connection_code_tool("QPushButton", "clicked", "MainWindow", "onButtonClicked", service)
    print("\n--- GENERATE CONNECTION CODE RESULT ---")
    print(conn_res[:300] + "...\n")
    
    # 3. debug_connection_error
    logger.info("Running debug_connection_error...")
    debug_res = debug_connection_error_tool("QObject::connect: No such slot MainWindow::onButtonClicked()", service)
    print("\n--- DEBUG RESULT ---")
    print(debug_res[:300] + "...\n")
    
    # 4. generate_custom_signal_example
    logger.info("Running generate_custom_signal_example...")
    example_res = generate_custom_signal_example_tool("Custom signal that emits a list of integers", service)
    print("\n--- GENERATE EXAMPLE RESULT ---")
    print(example_res[:300] + "...\n")

if __name__ == "__main__":
    test_imports()
    service = test_llm_service()
    if service:
        # Check if keys are set
        has_openai = bool(os.getenv("OPENAI_API_KEY"))
        has_gemini = bool(os.getenv("GEMINI_API_KEY"))
        if not (has_openai or has_gemini):
            logger.warning("No API keys set in .env. Tools will execute using fallback/error templates.")
        test_tools(service)
    else:
        logger.error("LLM Service could not be initialized.")
