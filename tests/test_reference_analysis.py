import asyncio
import unittest

from reference_analysis import analyze_folder


class ReferenceAnalysisTests(unittest.TestCase):
    def test_missing_optional_folder_returns_empty_reference_set(self):
        result = asyncio.run(analyze_folder(None))
        self.assertEqual(result["references"], [])
        self.assertEqual(result["status"], "no_external_reference_media")

    def test_empty_folder_does_not_abort_pipeline(self):
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            result = asyncio.run(analyze_folder(folder))
        self.assertEqual(result["references"], [])
        self.assertEqual(result["status"], "empty_reference_folder")


if __name__ == "__main__":
    unittest.main()
