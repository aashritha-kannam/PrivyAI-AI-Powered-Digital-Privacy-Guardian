
from collections import Counter


RISK_WEIGHTS = {
    "Email": 15,
    "Phone Number": 20,
    "Aadhaar Number": 30,
    "PAN Number": 30,
    "IFSC Code": 25,
    "Person Name": 10,
    "Location": 15,
    "Face": 20,
    "QR Code": 15
}


def calculate_risk(detections):

    score = 0

    counts = Counter(
        item["category"]
        for item in detections
    )

    for category, count in counts.items():

        score += (
            RISK_WEIGHTS.get(category, 10)
            * count
        )

    score = min(score, 100)

    if score >= 60:
        level = "High"

    elif score >= 25:
        level = "Medium"

    else:
        level = "Low"

    recommendations = []

    if counts["Email"]:
        recommendations.append(
            "Review exposed email addresses."
        )

    if counts["Phone Number"]:
        recommendations.append(
            "Hide exposed phone numbers."
        )

    if counts["Aadhaar Number"] or counts["PAN Number"]:
        recommendations.append(
            "Protect identification information."
        )

    if counts["Face"]:
        recommendations.append(
            "Review detected faces before sharing."
        )

    if counts["QR Code"]:
        recommendations.append(
            "Review QR codes before sharing."
        )

    if counts["Location"]:
        recommendations.append(
            "Review potentially exposed locations."
        )

    if not recommendations:
        recommendations.append(
            "No supported sensitive patterns detected. "
            "Manual review is still recommended."
        )

    return {
        "score": score,
        "level": level,
        "total": len(detections),
        "category_counts": dict(counts),
        "recommendations": recommendations
    }
