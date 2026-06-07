import logging
from services.llm import LLMService

logger = logging.getLogger("qt_signal_slot_agent.tools.examples")

def generate_custom_signal_example_tool(description: str, llm_service: LLMService) -> str:
    """Generates complete examples of custom signals and connections in Qt.
    
    Args:
        description: A text description of the custom signal (e.g. arguments, trigger context).
        llm_service: The initialized LLMService instance.
        
    Returns:
        Generated complete C++ and Python classes showing signal declaration, emission, and connection.
    """
    logger.info(f"Generating custom signal example for description: '{description}'")
    
    system_instruction = (
        "You are an expert Qt software engineer. Your task is to generate complete, modern, "
        "production-quality examples of custom signals and slots in Qt.\n"
        "For the C++ example:\n"
        "- Provide a complete header file definition inheriting from QObject.\n"
        "- Show the Q_OBJECT macro.\n"
        "- Declare the custom signal in the signals: section.\n"
        "- Show how to emit the signal using the 'emit' keyword (or natively).\n"
        "- Show a main() function or usage example illustrating instantiation, slot connection, and emission.\n\n"
        "For the Python (PySide6) example:\n"
        "- Provide a complete, runnable class definition inheriting from QObject.\n"
        "- Declare the custom Signal (using QtCore.Signal or QtCore.pyqtSignal).\n"
        "- Show emission and slot connection.\n\n"
        "Make sure to explain the code, specifically highlighting the types of parameters and memory management."
    )
    
    prompt = (
        f"Generate a custom signal example based on this description:\n\n"
        f"'{description}'\n\n"
        f"Please include:\n"
        f"1. A complete, runnable C++ header/source snippet.\n"
        f"2. A complete, runnable Python (PySide6) snippet.\n"
        f"3. A detailed explanation of how they work, how values are passed, and best practices."
    )
    
    try:
        response = llm_service.generate_text(prompt=prompt, system_instruction=system_instruction)
        return response
    except Exception as e:
        logger.error(f"Error in generate_custom_signal_example_tool: {e}", exc_info=True)
        return f"Error: Failed to generate custom signal example. Reason: {e}"
