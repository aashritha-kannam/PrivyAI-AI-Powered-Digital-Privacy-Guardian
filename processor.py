
import pytesseract
import fitz

from PIL import Image, ImageDraw
from pytesseract import Output

from detector import detect_sensitive_information
from vision import analyze_image


# Tesseract configuration
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


def process_image(image):

    image = image.convert("RGB")

    data = pytesseract.image_to_data(
        image,
        output_type=Output.DICT,
        config="--psm 6"
    )

    lines = {}

    for i, word in enumerate(data["text"]):

        word = word.strip()

        if not word:
            continue

        key = (
            data["page_num"][i],
            data["block_num"][i],
            data["par_num"][i],
            data["line_num"][i]
        )

        if key not in lines:
            lines[key] = []

        x = data["left"][i]
        y = data["top"][i]
        w = data["width"][i]
        h = data["height"][i]

        lines[key].append({
            "word": word,
            "box": (x, y, x+w, y+h)
        })

    results = []

    # Detect sensitive text
    for words in lines.values():

        text = " ".join(
            item["word"] for item in words
        )

        detections = detect_sensitive_information(text)

        for detection in detections:

            start = detection["start"]
            end = detection["end"]

            current = 0
            matched_boxes = []

            for item in words:

                word = item["word"]

                word_start = current
                word_end = current + len(word)

                if (
                    start < word_end
                    and end > word_start
                ):
                    matched_boxes.append(
                        item["box"]
                    )

                current = word_end + 1

            if not matched_boxes:
                continue

            box = (
                min(b[0] for b in matched_boxes),
                min(b[1] for b in matched_boxes),
                max(b[2] for b in matched_boxes),
                max(b[3] for b in matched_boxes)
            )

            results.append({
                **detection,
                "box": box
            })

    # Detect faces and QR codes
    vision_results = analyze_image(image)

    results.extend(vision_results)

    return results


def process_pdf(pdf_bytes):

    document = fitz.open(
        stream=pdf_bytes,
        filetype="pdf"
    )

    pages = []

    for page in document:

        pix = page.get_pixmap(
            matrix=fitz.Matrix(2, 2),
            alpha=False
        )

        image = Image.frombytes(
            "RGB",
            [pix.width, pix.height],
            pix.samples
        )

        pages.append(image)

    document.close()

    return pages


def highlight_image(image, results):

    output = image.convert("RGB").copy()

    draw = ImageDraw.Draw(output)

    for item in results:

        x1, y1, x2, y2 = item["box"]

        draw.rectangle(
            (x1, y1, x2, y2),
            outline="red",
            width=3
        )

    return output


def redact_image(image, results, selected_categories):

    output = image.convert("RGB").copy()

    draw = ImageDraw.Draw(output)

    for item in results:

        if item["category"] in selected_categories:

            x1, y1, x2, y2 = item["box"]

            draw.rectangle(
                (x1, y1, x2, y2),
                fill="black"
            )

    return output
