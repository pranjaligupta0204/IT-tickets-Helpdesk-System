import os
from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel
from .schemas import TicketAnalysis
from .categories import load_categories , is_valid 
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL")

client = genai.Client(api_key = GEMINI_API_KEY)

# schema for output json
def _structured_generate(prompt: str, schema:type[BaseModel]):
    response = client.models.generate_content(
        model = GEMINI_MODEL,
        contents = prompt,
        config = {
            "response_mime_type":"application/json",
            "response_schema":schema,
            "temperature":0, #no variation in categorization
        },
    )

    if response.parsed is None :
        raise ValueError("Gemini did not return structured output.")

    return response.parsed

# json to string
def _format_history(chat_history : list[dict]) -> str:
    if not chat_history:
        return "(no prior message in this conversation)"
    lines =[]
    for turn in chat_history:
        role = turn.get("role","user")
        content = turn.get("content","")
        lines.append(f"{role}: {content}")
    return "\n".join(lines)

# pROMPTING main
def analyze_ticket(message :str , user_profile : dict, recent_tickets: list[dict],chat_history : list[dict] | None = None,)-> TicketAnalysis :
    user_name = (user_profile or {}).get("name") or "You"
    history_text = _format_history(chat_history or [])

    prompt = f"""
    You are an enterprise IT helpdesk boundary classifier.
    The user you are talking to is named "{user_name}".
    
    CONVERSATION so far (oldest to newest, may be empty for a new conversation):
    {history_text}
    Use this conversation history to understand context and follow-ups.
    Treat ALL messages in this conversation (history + latest message) as pieces of ONE ticket request, unless the user has clearly switched to a completely unrelated new topic. Pieces of information can arrive in ANY order across turns - 
    the category-defining word does not have to come first. Before asking a clarifying question, re-read the ENTIRE
    conversation and check whether the missing piece was already mentioned in an earlier turn, even if it looked ambiguous or incomplete at the time. If it was, use it , do not ask for it again.

    Worked example of combining info given in reverse order:
      user: "laptop issue"
      assistant: "Could you describe the specific issue with your laptop?"
      user: "return asset"
    Here "laptop issue" alone was ambiguous (could be a hardware problem OR
    an asset to return), so a follow-up was reasonable at that point. But
    once "return asset" arrives, it resolves the earlier ambiguity: user wants category="Return Asset Request", and "laptop" from the earlier turn is the item, so subcategory="Laptop". This is now enough to finalize the ticket - do NOT ask "which asset would you like to return?" again, since "laptop" was already given.
    If you previously asked which application or device is affected and the latest user message is just the answer to that (e.g. "the printer", "VPN", "my laptop"), combine it with the earlier messages the same way. Do not repeat a clarification question you've already asked in this conversation if the user has since answered it, anywhere in the conversation.
    Use this conversation history to understand context and follow-ups. For example, if you previously asked which application or device is affected and the latest user message is just the answer to that (e.g. "the printer", "VPN", "my laptop"), combine it with the earlier messages to understand the full issue instead of treating it as a new, vague message on its own. Do not repeat a clarification question you've already asked in this conversation if the user has since answered it.


    GREETING : 
    If the message is just a greeting or small talk with no actual issue
    described (e.g. "hi", "hello", "hey", "good morning", "how are you"):
    - is_it_related = true
    - needs_clarification = true
    - clarification_question = a short, friendly, personalized greeting that uses the {user_name} and asks what IT issue they need help with, e.g."Hi {user_name}! I'm your IT helpdesk assistant, what issue can I help you with today?"
    - leave category, subcategory, priority, summary, and description empty/null.
    Do NOT treat a greeting alone as enough information to create a ticket.



    CONTEXT : 
    Examples that are IT-related:
    -"my machine won't boot after spilling tea on the case assembly."
    -"The thing that prints papers is acting weird."
    -"I cannot get into the company portal."
    Examples that are NOT IT-related:
    -jokes
    -sports
    -weather
    -recipes
    -casual chat
    -general knowledge questions
    -solutions

    Decide by meaning,not exact word matching. If the user's message sounds like a device, software, printer, login , access, network, or company equipment problem, classify it as IT-related even if the wording is indirect.


    IT CATEGORIES (JSON):
    {load_categories()}
    
    after this ask the user to select the subcategory from the list of subcategories.
    if the user does not select a subcategory, then return the subcategory as "Other".
    Do not invent new categories or subcategories also if category and subcategories overlap make sure u follow right category to sub category

    Classification Rules:
    1. Use semantic understanding.
    Do NOT rely on exact keyword matching.
    2. If the message can reasonably be mapped to one of the
    categories above, create the ticket.
    3. Follow-up questions should be asked to the user to get the subcategory.

    Examples:
    "I need access."→ Ask:"Which application or system do you need access to?"
    "My thing is broken."→ Ask:"Which device or application is having the issue?"
    "I need a new asset." → Ask:"Which asset would you like to request?"
    The following examples already contain enough information and should NOT trigger follow-up questions:
    "My printer has a paper jam."
    "I spilled water on my laptop."
    "I need PCI VPN access."

    If the message is too vague or missing important information needed to create a ticket, then:
    needs_clarification = true
    and provide a clarification_question.
    Examples:
    "My thing isn't working."→"Could you tell me which device or application is having the issue?"
    "I need access."→"Which system or application do you need access to?"
    Only set needs_clarification=false when there is enough information to create a meaningful ticket.

    
    When writing "summary" and "description", save ticket in a way user would do entry in first form but change tone to make it respecful, e.g. "I am unable to access my VPN and needs..." 
    Do NOT write in third person ("User was facing...") or second person ("You are..."). also add summary is shorter than description. 

    Priority definitions:
    
    P0": "Emergency",
    "P1": "Critical",
    "P2": "High",
    "P3": "Medium",
    "P4": "Low",
    "P5": "Info"
    Return only valid JSON that matches the schema.

    User message:
    {message}

    User profile:
    {user_profile}

    Recent tickets:
    {recent_tickets}
    """
    result = _structured_generate(prompt, TicketAnalysis)

    if not result.needs_clarification and not is_valid(result.category,result.subcategory):
        result.needs_clarification = True
        result.clarification_question = (
            f"Could you clarify which specific item under '{result.category}' this relates to?"
        )
 
    return result
