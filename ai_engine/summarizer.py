
import re

def summarize_grievance(description, max_sentences=2):
    """
    Generate a short summary from a grievance description.
    """

    if not description or not description.strip():
        return ""

    sentences = re.split(r'(?<=[.!?])\s+', description.strip())

    summary = " ".join(sentences[:max_sentences])

    return summary
