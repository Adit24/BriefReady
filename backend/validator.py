
import re

from schemas import AnalysisResult


def normalize(text: str) -> set[str]:
    """Convert text into a comparable set of words."""
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def has_related_words(first: str, second: str) -> bool:
    """Check whether two descriptions share meaningful keywords."""
    first_words = normalize(first)
    second_words = normalize(second)

    if not first_words or not second_words:
        return False

    shared_words = first_words & second_words

    # Require at least two shared words to reduce accidental matches.
    return len(shared_words) >= 2


def validate_analysis(result: AnalysisResult) -> list[str]:
    """
    Check the analysis for common consistency problems.

    Warnings are advisory. They do not automatically change
    Gemini's classifications or remove any results.
    """
    warnings = []

    original_request = result.original_request

    # 1. Verify evidence in confirmed and unclear requirements.
    for requirement in result.confirmed + result.unclear:
        quote = (requirement.evidence_quote or "").strip()

        if not quote or quote not in original_request:
            warnings.append(
                f"Invalid evidence quote: '{requirement.item}'"
            )

    # 2. Check confirmed deliverables for valid evidence.
    for deliverable in result.deliverables:
        quote = deliverable.evidence_quote

        if deliverable.status == "confirmed":
            if not quote:
                warnings.append(
                    f"Confirmed deliverable has no evidence: "
                    f"'{deliverable.item}'"
                )
            elif quote not in original_request:
                warnings.append(
                    f"Confirmed deliverable has invalid evidence: "
                    f"'{deliverable.item}'"
                )

    # 4. Detect duplicate deliverables.
    seen_deliverables = set()

    for deliverable in result.deliverables:
        normalized_item = " ".join(
            deliverable.item.lower().split()
        )

        if normalized_item in seen_deliverables:
            warnings.append(
                f"Duplicate deliverable detected: "
                f"'{deliverable.item}'"
            )
        else:
            seen_deliverables.add(normalized_item)

    # 5. Detect duplicate client questions.
    seen_questions = set()

    for question in result.client_questions:
        normalized_question = " ".join(
            question.question.lower().split()
        )

        if normalized_question in seen_questions:
            warnings.append(
                f"Duplicate client question detected: "
                f"'{question.question}'"
            )
        else:
            seen_questions.add(normalized_question)

    # Remove repeated warning messages while preserving order.
    return list(dict.fromkeys(warnings))
