
import os
import json
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types
from groq import Groq

from schemas import AnalysisResult
from validator import validate_analysis


# --------------------------------------------------
# ENVIRONMENT CONFIGURATION
# --------------------------------------------------

load_dotenv(Path(__file__).with_name(".env"))

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GEMINI_API_KEY:
    raise RuntimeError("GEMINI_API_KEY is missing from backend/.env")

if not GROQ_API_KEY:
    raise RuntimeError("GROQ_API_KEY is missing from backend/.env")


# --------------------------------------------------
# AI CLIENTS
# --------------------------------------------------

gemini_client = genai.Client(
    api_key=GEMINI_API_KEY,
    http_options=types.HttpOptions(
        timeout=25000,
        retry_options=types.HttpRetryOptions(attempts=1)
    )
)

groq_client = Groq(
    api_key=GROQ_API_KEY,
    timeout=30.0,
    max_retries=0
)


PRIMARY_MODEL = "gemini-3.8-flash"
GROQ_MODEL = "openai/gpt-oss-120b"


# --------------------------------------------------
# AI PROVIDER FALLBACK
# --------------------------------------------------

def generate_with_fallback(prompt: str) -> str:

    # Try Gemini first.
    try:
        print(f"Trying primary provider: Gemini ({PRIMARY_MODEL})")

        response = gemini_client.models.generate_content(
            model=PRIMARY_MODEL,
            contents=prompt,
            config={
                "response_mime_type": "application/json",
                "response_schema": AnalysisResult,
            },
        )

        if response and response.text:
            print("Gemini completed successfully.")
            return response.text

        raise ValueError("Gemini returned an empty response.")

    except Exception as gemini_error:
        print(
            "Gemini failed. Switching to Groq. "
            f"Reason: {type(gemini_error).__name__}"
        )

    # Gemini failed. Try Groq.
    try:
        print(f"Trying backup provider: Groq ({GROQ_MODEL})")

        response = groq_client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            response_format={
                "type": "json_object"
            },
            max_completion_tokens=4096,
            reasoning_effort="low",
        )

        content = response.choices[0].message.content

        if not content:
            raise ValueError("Groq returned an empty response.")

        print("Groq completed successfully.")
        return content

    except Exception as groq_error:
        print(
            "Both AI providers failed. "
            f"Groq error: {type(groq_error).__name__}"
        )

        raise RuntimeError(
            "Both AI providers are temporarily unavailable. "
            "Please try again shortly."
        ) from groq_error


# --------------------------------------------------
# REQUEST ANALYSIS
# --------------------------------------------------

def normalize_analysis_data(data: dict) -> dict:
    """Normalize slightly different AI-provider field names to our schema."""

    def normalize_list(key, aliases, defaults):
        items = data.get(key, [])

        if not isinstance(items, list):
            data[key] = []
            return

        normalized = []

        for entry in items:
            if not isinstance(entry, dict):
                continue

            item = dict(entry)

            # Convert provider-specific names into our schema names.
            if "item" not in item:
                for alias in aliases:
                    if item.get(alias):
                        item["item"] = item[alias]
                        break

            # Supply safe defaults for omitted explanatory fields.
            for field, default in defaults.items():
                if not item.get(field):
                    item[field] = default(item) if callable(default) else default

            normalized.append(item)

        data[key] = normalized

    normalize_list(
    "confirmed",
    ["requirement"],
    {
        "evidence_quote": None,
        "explanation": "Explicitly stated in the original request."
    }
)

    normalize_list(
    "unclear",
    ["requirement"],
    {
        "evidence_quote": None,
        "explanation": "The request does not provide enough detail to confirm this."
    }
)

    normalize_list(
        "missing",
        ["decision"],
        {"why_it_matters": "This information is needed to define the project scope."}
    )

    normalize_list(
    "deliverables",
    ["deliverable"],
    {
        "evidence_quote": None,
        "status": lambda item: (
            "confirmed" if item.get("evidence_quote") else "to_confirm"
        )
    }
)

    normalize_list(
        "client_questions",
        [],
        {"reason": "Clarifying this will help finalize the project requirements."}
    )

    return data

def analyze_request(original_request: str) -> AnalysisResult:

    prompt = f"""
You are BriefReady, an evidence-first project requirement analyst.

Your job is to transform unstructured client requests into accurate,
traceable and actionable project requirements.

CLIENT REQUEST:
{original_request}

IMPORTANT: Follow every rule below.

1. REQUIREMENT EXTRACTION AND GRANULARITY

- Extract every independently identifiable requirement.
- Each distinct page, feature, functionality, constraint,
  deadline, responsibility or technical preference should
  normally be represented as a separate requirement.
- Do not combine multiple independent requirements into one item.
- Do not split one requirement into artificial duplicates.
- Preserve the client's intended meaning.
- Include project context where useful, but do not confuse
  project context with a separately requested feature.

Example:
"I need a website with a homepage, contact page and mobile support."

Extract separately:
- Website for the stated purpose.
- Homepage.
- Contact page.
- Mobile support.

2. CONFIRMED REQUIREMENTS

- Include information explicitly stated by the client.
- Each independent requirement must have its own item.
- Every item MUST have an exact evidence_quote copied
  verbatim from the original request.
- Do not treat assumptions or likely expectations as facts.

3. UNCLEAR REQUIREMENTS

- Include requirements that are mentioned but insufficiently
  specified.
- Identify exactly what information needs clarification.
- Give each unclear requirement its own evidence_quote.
- Explain why the wording is ambiguous or incomplete.

Examples:
- "Modern" without design references.
- "ASAP" without a specific deadline.
- "Membership plans" without explaining their functionality.
- When a requested deliverable is explicit but its implementation
  details are ambiguous, preserve the deliverable as confirmed
  and classify only the ambiguous implementation details as unclear.

4. MISSING DECISIONS

- Identify important project decisions that are not mentioned.
- Explain why each missing decision matters.
- Do not invent answers.
- Do not repeat an unclear requirement as a missing decision
  unless a genuinely separate decision is absent.

5. DELIVERABLES

- Extract individual deliverables wherever they are explicitly
  requested.
- Keep separate pages, sections and features separate when
  identifiable.
- Each confirmed deliverable must have an exact evidence_quote.
- Never turn an implied feature into a confirmed deliverable.
- Return an empty list if no deliverables are explicitly stated.

IMPORTANT CLASSIFICATION RULE:

- If the client explicitly requests a page, section, document,
  presentation or other deliverable, classify that deliverable
  as "confirmed".
- If the functionality of that deliverable is unspecified,
  classify only the functionality as "unclear".
- Do not mark an explicitly requested deliverable as
  "to_confirm" merely because its functionality needs clarification.

Example:
Client request: "Add membership plans to my website."

Correct classification:
Confirmed deliverable:
- Membership plans section/page.

Unclear requirement:
- Whether membership plans are informational or require
  online registration, payments and member management.

Deliverable status:
- "confirmed"

The existence of the requested section is confirmed.
Its advanced functionality is not.

6. CLIENT QUESTIONS

- Generate useful, specific questions that resolve uncertainty.
- Prioritize questions based on scope, dependencies, cost,
  technical impact and delivery risk.
- Use only high, medium or low priority.
- Avoid asking questions already answered by the client.
- Avoid repetitive questions.

7. DRAFT PROJECT BRIEF

Generate a professional, client-ready project brief.

FORMATTING RULES:
- Use clear, descriptive section headings in uppercase.
- Put each heading on its own line.
- Add a blank line between sections.
- Use bullet points for lists of requirements and decisions.
- Use numbered lists for deliverables and action steps.
- Keep paragraphs short and easy to read.
- Do not combine the entire brief into one paragraph.
- Do not use Markdown tables.
- Do not include unnecessary introductory commentary.
- The brief must remain readable when copied into a plain text document.

USE THIS STRUCTURE:

PROJECT BRIEF: [Project Name]

1. PROJECT OVERVIEW
Write a short summary using only confirmed information.

2. CONFIRMED REQUIREMENTS
- List each confirmed requirement separately.

3. CONFIRMED DELIVERABLES
1. List each explicitly requested deliverable separately.

4. ITEMS REQUIRING CLARIFICATION
- List each unclear requirement and explain what needs clarification.

5. ADDITIONAL DECISIONS TO CONFIRM
- List important missing decisions.

6. NEXT STEPS
- List the most important actions required before finalising the scope.

CONTENT RULES:
- Use only confirmed information as established facts.
- Clearly mark unresolved details as "To be confirmed".
- Do not invent dates, prices, technologies, features,
  responsibilities or project decisions.
- Omit sections that genuinely have no relevant information.
- Ensure the brief accurately reflects the original request.

8. EVIDENCE AND ACCURACY

- Never invent a quotation.
- Every confirmed and unclear requirement must have an exact
  substring from the original client request as evidence.
- Preserve the original wording, including punctuation.
- If a detail cannot be supported by the original request,
  do not classify it as confirmed.
- Accuracy is more important than producing a large number
  of requirements.

9. CONSISTENCY

- Avoid duplicate requirements across categories.
- Keep confirmed, unclear and missing decisions distinct.
- Ensure deliverables are consistent with the requirements.
- Ensure client questions address actual unresolved decisions.
- Do not manufacture requirements just to fill a category.

Return ONLY valid JSON matching the supplied response schema.

Required keys:
original_request, confirmed, unclear, missing, deliverables,
client_questions, draft_brief.
"""

    # --------------------------------------------------
    # GENERATE AI RESPONSE
    # --------------------------------------------------

    response_text = generate_with_fallback(prompt)

    if not response_text:
        raise ValueError("AI providers returned an empty response.")

    data = json.loads(response_text)
    data = normalize_analysis_data(data)

    # Never trust the model's copy of the original request.
    data["original_request"] = original_request

    # Validate response against the Pydantic schema.
    result = AnalysisResult.model_validate(data)

    # --------------------------------------------------
    # EVIDENCE VERIFICATION
    # --------------------------------------------------

    for requirement in result.confirmed + result.unclear:

        quote = requirement.evidence_quote.strip()

        if not quote or quote not in original_request:
            raise ValueError(
                f"Invalid evidence quote for requirement: "
                f"{requirement.item}"
            )

    for deliverable in result.deliverables:

        quote = deliverable.evidence_quote

        if quote is not None and quote not in original_request:
            raise ValueError(
                f"Invalid evidence quote for deliverable: "
                f"{deliverable.item}"
            )

        if deliverable.status == "confirmed" and not quote:
            raise ValueError(
                f"Confirmed deliverable has no evidence: "
                f"{deliverable.item}"
            )

    # --------------------------------------------------
    # DETERMINISTIC QUALITY VALIDATION
    # --------------------------------------------------

    result = result.model_copy(
        update={
            "validation_warnings": validate_analysis(result)
        }
    )

    return result
