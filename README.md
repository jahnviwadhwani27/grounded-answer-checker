# Grounded Answer Checker

A small Python prototype that checks claims in a customer support answer against a plain-text policy reference.

## How it works

The checker splits answers into claims, removes common stop words, and compares each claim with reference sentences using deterministic word-set similarity and claim-term coverage. Broad topic terms such as `customer`, `item`, and `return` are ignored when deciding whether claims are related, so generic overlap alone cannot create a partial-support verdict. A claim needs at least two shared content terms to count as related. Numeric and used/unused conflicts are also checked. Negation is used for contradiction only when the claim has enough specific overlap with a reference sentence.

- **SUPPORTED**: enough informative claim terms align with a reference sentence without a detected conflict.
- **NOT_SUPPORTED**: the reference does not provide enough relevant evidence.
- **PARTIALLY_SUPPORTED**: some specific details are shared, but the whole claim is not established.
- **CONTRADICTED**: a related statement has opposite detected negation.

The score is lexical similarity, not a probability. This is not a semantic fact-verification system.

## Requirements and commands (Windows PowerShell or CMD)

Python 3.8+ is recommended. There are no runtime dependencies. From the project directory:

```powershell
python main.py --reference examples/reference.txt --answer examples/supported_answer.txt
python main.py --reference examples/reference.txt --answer examples/unsupported_answer.txt
python main.py --reference examples/reference.txt --answer examples/partial_answer.txt
python -m unittest discover -s tests -v
```

The tests use Python's built-in `unittest` and run offline. For interactive input, run `python main.py`, paste a reference and answer in turn, and finish each with a line containing `END`.

## Verification

Verified by running all three CLI commands and `python -m unittest discover -s tests -v`:

- Supported example: **SUPPORTED** (all four claims supported).
- Unsupported example: **NOT_SUPPORTED** (all three claims not supported).
- Partial example: **PARTIALLY_SUPPORTED** (two supported claims and one not supported claim).
- Test suite: **7 tests passed**, including the customized-items regression, empty input, and contradiction detection.

## Project files

```text
checker.py
main.py
examples/
tests/test_checker.py
README.md
requirements.txt
.gitignore
```

## Limitations and next improvement

Claim splitting, keyword matching, and negation detection are heuristic. Filtering broad terms can miss real paraphrases, while a matching pair of content words may still be coincidental. Numeric and qualifier checks cover simple patterns only. More time could go toward extracting policy entities, limits, and exception conditions before matching.
