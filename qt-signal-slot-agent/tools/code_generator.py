import logging
from services.llm import LLMService

logger = logging.getLogger("qt_signal_slot_agent.tools.code_generator")

def generate_connection_code_tool(
    sender_class: str,
    signal_name: str,
    receiver_class: str,
    slot_name: str,
    llm_service: LLMService
) -> str:
    """Generates modern Qt connection code for C++ and Python and explains it line-by-line.
    
    Args:
        sender_class: The class name of the sending object.
        signal_name: The name of the signal being emitted.
        receiver_class: The class name of the receiving object.
        slot_name: The name of the receiving slot.
        llm_service: The initialized LLMService instance.
        
    Returns:
        Generated code snippet and explanation in Markdown format.
    """
    logger.info(
        f"Generating connection code: {sender_class}::"
        f"{signal_name} -> {receiver_class}::{slot_name}"
    )
    
    system_instruction = (
        "You are an expert Qt software engineer. Your task is to generate clean, modern "
        "Qt signal-slot connection code. You must provide examples for both C++ (using modern Qt5/Qt6 "
        "pointer-to-member-function syntax) and Python (PySide6/PyQt6 syntax). "
        "Always explain the code step-by-step, explaining the role of the sender, signal, receiver, and slot. "
        "Mention details such as connection types (e.g., Direct, Queued, Auto) and signature matching requirements."
    )
    
    prompt = (
        f"Please generate connection code for linking:\n"
        f"- Sender Class: {sender_class}\n"
        f"- Signal Name: {signal_name}\n"
        f"- Receiver Class: {receiver_class}\n"
        f"- Slot Name: {slot_name}\n\n"
        f"Provide the exact C++ connection code using modern C++ pointer-to-member-function syntax:\n"
        f"connect(sender, &{sender_class}::{signal_name}, receiver, &{receiver_class}::{slot_name});\n\n"
        f"Provide the Python equivalent code.\n"
        f"Then explain each element of the connection and details about signature matching."
    )
    
    try:
        response = llm_service.generate_text(prompt=prompt, system_instruction=system_instruction)
        return response
    except Exception as e:
        logger.error(f"Error in generate_connection_code_tool: {e}", exc_info=True)
        # Fallback template if LLM fails
        fallback = (
            f"### Generated Qt Connection Code (Fallback)\n\n"
            f"**C++ (Qt5/Qt6 pointer-to-member-function syntax):**\n"
            f"```cpp\n"
            f"// Assuming 'sender' is a pointer to {sender_class} and 'receiver' is a pointer to {receiver_class}\n"
            f"QObject::connect(\n"
            f"    sender,\n"
            f"    &{sender_class}::{signal_name},\n"
            f"    receiver,\n"
            f"    &{receiver_class}::{slot_name}\n"
            f");\n"
            f"```\n\n"
            f"**Python (PySide6 / PyQt6 syntax):**\n"
            f"```python\n"
            f"# Assuming 'sender' is an instance of {sender_class} and 'receiver' is an instance of {receiver_class}\n"
            f"sender.{signal_name}.connect(receiver.{slot_name})\n"
            f"```\n\n"
            f"**Explanation:**\n"
            f"1. **Sender Object (`sender`)**: An instance of `{sender_class}` that initiates the communication by emitting a signal.\n"
            f"2. **Signal (`&{sender_class}::{signal_name}`)**: The specific notification emitted by the sender.\n"
            f"3. **Receiver Object (`receiver`)**: An instance of `{receiver_class}` that listens for the signal.\n"
            f"4. **Slot (`&{receiver_class}::{slot_name}`)**: The method or function in the receiver class that is called when the signal is emitted.\n\n"
            f"*Note: Standard template fallback was used due to an LLM error: {e}*"
        )
        return fallback
