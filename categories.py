import json
from pathlib import Path
 
CATEGORY_PATH = Path("D:/DDocuments/intern/helpdesk_ai/app/categories.json")
 
def load_categories() -> dict:
    with open(CATEGORY_PATH, "r", encoding="utf-8") as f:
        return json.load(f)["categories"]
 
def get_subcategories(category: str) -> list[str]:
    return load_categories().get(category, [])

# guardrail 
def is_valid(category:str, subcategory:str) -> bool :
    valid_subs = load_categories().get(category)
    return valid_subs is not None and subcategory in valid_subs
