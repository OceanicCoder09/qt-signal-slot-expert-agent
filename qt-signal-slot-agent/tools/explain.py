import logging
from services.llm import LLMService

logger = logging.getLogger("qt_signal_slot_agent.tools.explain")

def explain_signal_slot_tool(query: str, llm_service: LLMService) -> str:
    """Explains Qt signals and slots concepts based on a user's query.
    
    Args:
        query: The conceptual question about signals and slots.
        llm_service: The initialized LLMService instance.
        
    Returns:
        A formatted explanation from the LLM.
    """
    logger.info(f"Explaining signal/slot concept for query: '{query}'")
    
    system_instruction = (
        "You are an expert Qt software engineer. Your goal is to explain Qt's signals and slots "
        "mechanism to developers. Provide clear, detailed, and technically accurate explanations. "
        "Always use beginner-friendly yet professional language. Use Markdown formatting. "
        "Include short, clean, and properly highlighted code snippets (either in C++ or Python depending on relevance) "
        "to illustrate your explanation where helpful. Address key concepts such as the Q_OBJECT macro, "
        "moc (Meta-Object Compiler), modern connection syntax, and differences between Qt5 and Qt6 if applicable."
    )
    
    prompt = f"Please explain the following concept or answer this question about Qt signals and slots:\n\n'{query}'"
    
    try:
        explanation = llm_service.generate_text(prompt=prompt, system_instruction=system_instruction)
        return explanation
    except Exception as e:
        logger.error(f"Error in explain_signal_slot_tool: {e}", exc_info=True)
        return f"Error: Unable to generate explanation. Reason: {e}"
