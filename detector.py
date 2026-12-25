
import re
import spacy


try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    nlp = None


PATTERNS = {
    "Email": (
        r"\b[A-Za-z0-9._%+-]+@"
        r"[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
    ),

    "Phone Number": (
        r"(?<!\d)(?:\+91[\s-]?)?"
        r"[6-9]\d{9}(?!\d)"
    ),

    "Aadhaar Number": (
        r"(?<!\d)(?:\d{4}[\s-]?){2}\d{4}(?!\d)"
    ),

    "PAN Number": (
        r"\b[A-Z]{5}\d{4}[A-Z]\b"
    ),

    "IFSC Code": (
        r"\b[A-Z]{4}0[A-Z0-9]{6}\b"
    )
}


def detect_sensitive_information(text):

    results = []

    for category, pattern in PATTERNS.items():

        for match in re.finditer(
            pattern,
            text,
            re.IGNORECASE
        ):

            results.append({
                "category": category,
                "text": match.group(),
                "start": match.start(),
                "end": match.end(),
                "risk": "High",
                "confidence": 0.99
            })

    # NLP entity detection
    if nlp:

        doc = nlp(text)

        for entity in doc.ents:

            if entity.label_ in [
                "PERSON",
                "GPE",
                "LOC",
                "FAC"
            ]:

                category = (
                    "Person Name"
                    if entity.label_ == "PERSON"
                    else "Location"
                )

                results.append({
                    "category": category,
                    "text": entity.text,
                    "start": entity.start_char,
                    "end": entity.end_char,
                    "risk": "Medium",
                    "confidence": 0.85
                })

    # Remove overlapping duplicate detections
    results.sort(
        key=lambda x: (
            x["start"],
            -(x["end"] - x["start"])
        )
    )

    unique = []

    for item in results:

        duplicate = any(
            item["start"] < old["end"]
            and item["end"] > old["start"]
            for old in unique
        )

        if not duplicate:
            unique.append(item)

    return unique
