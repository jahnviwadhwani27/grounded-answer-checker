import unittest
from pathlib import Path
from checker import check_answer

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"


def run_example(name):
    reference = (EXAMPLES / "reference.txt").read_text(encoding="utf-8-sig")
    answer = (EXAMPLES / name).read_text(encoding="utf-8-sig")
    return check_answer(reference, answer)


class CheckerTests(unittest.TestCase):
    def test_supported_example(self):
        result = run_example("supported_answer.txt")
        self.assertEqual(result["overall_verdict"], "SUPPORTED")
        self.assertTrue(all(c["verdict"] == "SUPPORTED" for c in result["claims"]))

    def test_unused_return_claim_is_supported(self):
        reference = "Customers may return unused items within 30 days of delivery for a refund."
        answer = "Customers may return unused items within 30 days of delivery for a refund."
        self.assertEqual(check_answer(reference, answer)["claims"][0]["verdict"], "SUPPORTED")

    def test_unsupported_example(self):
        self.assertEqual(run_example("unsupported_answer.txt")["overall_verdict"], "NOT_SUPPORTED")

    def test_partial_example(self):
        self.assertEqual(run_example("partial_answer.txt")["overall_verdict"], "PARTIALLY_SUPPORTED")

    def test_customized_items_for_any_reason_is_not_supported(self):
        reference = (EXAMPLES / "reference.txt").read_text(encoding="utf-8-sig")
        claim = "Customers can also return customized items for any reason."
        result = check_answer(reference, claim)
        self.assertEqual(result["claims"][0]["verdict"], "NOT_SUPPORTED")
    def test_empty_input_and_result_structure(self):
        self.assertEqual(check_answer("", ""), {"overall_verdict": "NOT_SUPPORTED", "claims": []})
        result = check_answer("Returns allowed within 30 days.", "Returns allowed within 30 days.")
        self.assertEqual(set(result), {"overall_verdict", "claims"})
        self.assertTrue({"claim", "verdict", "score", "explanation"} <= set(result["claims"][0]))

    def test_contradiction(self):
        result = check_answer("Shipping fees are not refundable.", "Shipping fees are refundable.")
        self.assertEqual(result["claims"][0]["verdict"], "CONTRADICTED")


if __name__ == "__main__":
    unittest.main()

