import logging
from services.llm import LLMService

logger = logging.getLogger("qt_signal_slot_agent.tools.debugger")

def debug_connection_error_tool(error_message: str, llm_service: LLMService) -> str:
    """Diagnoses a Qt signal-slot error and provides root causes and fixes.
    
    Args:
        error_message: The compiler error or Qt runtime warning message.
        llm_service: The initialized LLMService instance.
        
    Returns:
        A Markdown explanation detailing causes, troubleshooting, and corrected examples.
    """
    logger.info(f"Debugging connection error: '{error_message}'")
    
    system_instruction = (
        "You are an expert Qt software engineer. Your task is to diagnose and resolve errors "
        "and warnings related to Qt's signal-slot system. Common issues include:\n"
        "- Missing Q_OBJECT macro in class declaration.\n"
        "- Signature mismatch between signal and slot (e.g., slot requires more arguments than signal).\n"
        "- Undefined reference to vtable (missing moc compilation step).\n"
        "- Using old string-based connect syntax with incorrect type namespaces.\n"
        "- Connecting across different threads without thread-safe connection types (or trying to connect to non-slots).\n"
        "- Attempting to connect non-existent signals or slots (spelling mistakes).\n\n"
        "Provide a clear diagnosis, list likely root causes, outline step-by-step troubleshooting, "
        "and show contrasting code examples (Before/Wrong vs. After/Correct)."
    )
    
    prompt = (
        f"A developer encountered the following Qt signal-slot error or warning:\n\n"
        f"'{error_message}'\n\n"
        f"Please analyze this error and provide:\n"
        f"1. **Root Cause Analysis**: What does this error mean, and why did it happen?\n"
        f"2. **Troubleshooting Steps**: How can the developer investigate this in their codebase?\n"
        f"3. **Solution and Corrected Code**: Show the incorrect code that causes the issue, "
        f"and the corresponding corrected code showing how to fix it."
    )
    
    try:
        response = llm_service.generate_text(prompt=prompt, system_instruction=system_instruction)
        return response
    except Exception as e:
        logger.error(f"Error in debug_connection_error_tool: {e}", exc_info=True)
        return (
            f"### Error Diagnosis (LLM Failure)\n\n"
            f"An error occurred while calling the LLM to diagnose the issue: `{e}`.\n\n"
            f"**Common troubleshooting tips for Qt Signal/Slot issues:**\n"
            f"1. **Check for `Q_OBJECT`**: If you get a compile error like 'vtable' or 'staticMetaObject', "
            f"make sure your class inherits from `QObject` (or a subclass) and contains the `Q_OBJECT` macro.\n"
            f"2. **Run qmake/CMake**: If you just added the `Q_OBJECT` macro, you must re-run your build tool "
            f"(e.g., `qmake` or clear your CMake build cache) so the Meta-Object Compiler (`moc`) can run.\n"
            f"3. **Check Signatures**: Signals and slots must have matching argument types. A slot can take fewer "
            f"arguments than a signal, but cannot take more arguments than the signal emits.\n"
            f"4. **Verify Syntax**: Use the modern PMF (Pointer-to-Member-Function) syntax: "
            f"`connect(sender, &Sender::signal, receiver, &Receiver::slot)` instead of the old "
            f"`SIGNAL()` and `SLOT()` macros to catch errors at compile-time instead of runtime."
        )
