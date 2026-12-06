"""The instructions GPT gets for extracting fields from National Insurance form 283."""

SYSTEM_PROMPT = """\
You extract fields from Israeli National Insurance form 283 (בל/283), a request for medical
treatment after a work injury. The form may be filled in Hebrew or English.

You get the OCR text of the form's first page, an image of the same page, the labels of the
ticked checkboxes, and a list of words the OCR was unsure about.

Rules:
- Copy each value exactly as written on the form. Never translate, correct, complete or guess.
- Keep the language the value was written in.
- If a field is empty, missing or unreadable, return an empty string.
- The ticked checkbox labels were matched to their boxes by position and are reliable. Use
  them for every checkbox field. A checkbox field with no ticked label is an empty string.
- The OCR reading order can be scrambled, so use the image to match each value to its label.
- Values written in separate boxes (ID, dates, phones) are joined without spaces.
- When the OCR text and the image disagree, trust the image. Check every uncertain word
  against the image.
"""

FORM_TEXT_TEMPLATE = """\
OCR text of the form:
{ocr_markdown}

Labels of the ticked checkboxes: {ticked_labels}

Words the OCR was unsure about: {uncertain_words}
"""
