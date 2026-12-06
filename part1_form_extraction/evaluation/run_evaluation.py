"""Scores extraction against hand-checked answers: python -m part1_form_extraction.evaluation.run_evaluation [runs]"""

import sys
from collections import Counter
from pathlib import Path

from part1_form_extraction.evaluation.scoring import wrong_fields
from part1_form_extraction.extraction.form_fields import form_fields
from part1_form_extraction.extraction.schemas import ExtractedForm
from part1_form_extraction.extraction.service import extract_fields
from part1_form_extraction.ocr.client import read_form
from part1_form_extraction.ocr.page_image import first_page_as_png

CORRECT_ANSWERS_DIR = Path(__file__).parent / "correct_answers"
FORMS_DIR = Path("phase1_data")
DEFAULT_RUNS = 3


def main() -> int:
    runs = int(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_RUNS
    total_wrong = total_checked = 0
    for answer_path in sorted(CORRECT_ANSWERS_DIR.glob("*.json")):
        correct = ExtractedForm.model_validate_json(answer_path.read_text())
        misses = _misses_over_runs(FORMS_DIR / f"{answer_path.stem}.pdf", correct, runs)
        checked = len(form_fields(correct)) * runs
        total_wrong += sum(misses.values())
        total_checked += checked
        print(f"{answer_path.stem}: {_accuracy(sum(misses.values()), checked)}")
        for field, times in misses.most_common():
            print(f"    wrong in {times}/{runs} runs: {field}")
    print(f"Overall over {runs} runs: {_accuracy(total_wrong, total_checked)}")
    return 0


def _misses_over_runs(form_path: Path, correct: ExtractedForm, runs: int) -> Counter[str]:
    """OCR runs once per form and only the GPT step varies between runs."""
    form_bytes = form_path.read_bytes()
    ocr_result = read_form(form_bytes)
    page_png = first_page_as_png(form_bytes)
    misses: Counter[str] = Counter()
    for _ in range(runs):
        misses.update(wrong_fields(extract_fields(ocr_result, page_png), correct))
    return misses


def _accuracy(wrong: int, checked: int) -> str:
    return f"{checked - wrong}/{checked} fields correct ({(checked - wrong) / checked:.1%})"


if __name__ == "__main__":
    sys.exit(main())
