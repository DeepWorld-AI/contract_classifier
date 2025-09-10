import os
import azure.functions as func
import openai
from dotenv import load_dotenv
import json

# Load environment variables from .env file
load_dotenv()
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
# For OpenRouter
OPENROUTER_API_KEY = os.getenv('OPENROUTER_API_KEY')
SITE_URL = os.getenv('SITE_URL', '')
SITE_NAME = os.getenv('SITE_NAME', '')

CATEGORIES = [
    "Intake & Filing",
    "Metadata Extraction",
    "Notifications & Reminders",
    "Search & Retrieval",
    "Clerical Obligation Tracking",
    "Basic Workflow Routing",
    "Descriptive Reporting"
]

CATEGORY_EXAMPLES = {
    "Intake & Filing": [
        "Log this executed contract into the system.",
        "File this amendment under the master agreement.",
        "Attach supporting documents (insurance certificates, schedules, exhibits).",
        "Upload signed copy of the agreement to the repository.",
        "Index this agreement under vendor records.",
        "Save this draft contract for internal review.",
        "Add this executed NDA to the company contract archive."
    ],
    "Metadata Extraction": [
        "Extract start date, end date, and renewal terms.",
        "Identify counterparty and contract type (NDA, MSA, SOW).",
        "Tag this contract with the right business unit or project code.",
        "Parse governing law and jurisdiction.",
        "Extract financial terms including payment schedule.",
        "Identify key obligations of both parties.",
        "Detect auto-renewal clauses in this contract."
    ],
    "Notifications & Reminders": [
        "Set a reminder 30/60/90 days before renewal.",
        "Notify the contract owner about an upcoming obligation.",
        "Send a quarterly compliance reminder to Vendor X.",
        "Alert Finance about upcoming payment due dates.",
        "Remind Legal about the contract review deadline.",
        "Schedule a notification for contract expiration.",
        "Trigger an email reminder 10 days before termination."
    ],
    "Search & Retrieval": [
        "Find all contracts with Vendor Y.",
        "Show me all active NDAs.",
        "List contracts expiring this quarter.",
        "Pull all contracts signed in the last 30 days.",
        "Retrieve all contracts above $1M value.",
        "Search for contracts tagged with Marketing department.",
        "Get all terminated contracts in the past year."
    ],
    "Clerical Obligation Tracking": [
        "Log delivery milestones for this contract.",
        "Confirm receipt of Vendor X’s insurance certificate and store it.",
        "Track payment terms (Net 30, Net 60).",
        "Record completion of Vendor Y’s service obligations.",
        "Monitor ongoing compliance requirements.",
        "Track invoice submissions and approvals.",
        "Log recurring reporting obligations from the supplier."
    ],
    "Basic Workflow Routing": [
        "Route this amendment to Legal for review.",
        "Assign this contract to Procurement Ops.",
        "Escalate this issue to John (contract owner).",
        "Send a follow-up email to Vendor reminding them of missing documents.",
        "Forward the contract draft to Finance for budget approval.",
        "Send this contract to Compliance for policy validation.",
        "Route NDA to HR for onboarding vendor approval."
    ],
    "Descriptive Reporting": [
        "How many active contracts do we have?",
        "Give me a list of contracts by department.",
        "Show all contracts above $50,000 in value.",
        "Generate a summary of contracts by renewal status.",
        "Provide a report of contracts expiring in 2025.",
        "List contracts categorized by risk level.",
        "Create a dashboard of contracts by business unit."
    ]
}

SYSTEM_PROMPT = (
    "You are a contract domain prompt classifier. "
    "Given a user prompt, classify it into one of the following categories: "
    f"{', '.join(CATEGORIES)}. "
    "If the prompt is not related to contract domain, respond with 'Out of Domain'. "
    "Here are examples for each category: "
    f"{CATEGORY_EXAMPLES}. "
    "Return only the category name or 'Out of Domain'."
)



# --- OpenAI endpoint ---
def classify_prompt(prompt: str) -> str:
    client = openai.OpenAI(api_key=OPENAI_API_KEY)
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ],
        max_tokens=10,
        temperature=0
    )
    category = response.choices[0].message.content.strip()
    return category


##====================================================================================================
# --- OpenRouter endpoint ---
def classify_prompt_openrouter(prompt: str) -> str:
    client = openai.OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=OPENROUTER_API_KEY,
    )
    response = client.chat.completions.create(
        extra_headers={
            "HTTP-Referer": SITE_URL,
            "X-Title": SITE_NAME,
        },
        extra_body={},
        model="deepseek/deepseek-chat-v3.1:free",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ],
        max_tokens=10,
        temperature=0
    )
    category = response.choices[0].message.content.strip()
    return category




app = func.FunctionApp()
# --- OpenAI endpoint ---
@app.route(route="ClassifierFunction", auth_level=func.AuthLevel.ANONYMOUS)
def ClassifierFunction(req: func.HttpRequest) -> func.HttpResponse:
    try:
        req_body = req.get_json()
        prompt = req_body.get('prompt')
        if not prompt:
            return func.HttpResponse(
                json.dumps({"error": "Missing 'prompt' in request body."}),
                status_code=400,
                mimetype="application/json"
            )
        result = classify_prompt(prompt)
        return func.HttpResponse(
            json.dumps({"category": result}),
            status_code=200,
            mimetype="application/json"
        )
    except Exception as e:
        return func.HttpResponse(
            json.dumps({"error": str(e)}),
            status_code=500,
            mimetype="application/json"
        )
##====================================================================================================
# --- OpenRouter endpoint ---
@app.route(route="ClassifierFunctionOpenRouter", auth_level=func.AuthLevel.ANONYMOUS)
def ClassifierFunctionOpenRouter(req: func.HttpRequest) -> func.HttpResponse:
    try:
        req_body = req.get_json()
        prompt = req_body.get('prompt')
        if not prompt:
            return func.HttpResponse(
                json.dumps({"error": "Missing 'prompt' in request body."}),
                status_code=400,
                mimetype="application/json"
            )
        result = classify_prompt_openrouter(prompt)
        return func.HttpResponse(
            json.dumps({"category": result}),
            status_code=200,
            mimetype="application/json"
        )
    except Exception as e:
        return func.HttpResponse(
            json.dumps({"error": str(e)}),
            status_code=500,
            mimetype="application/json"
        )
    
    