import unittest

from pipeline.generation.overview import is_overview


class IsOverviewTest(unittest.TestCase):
    def test_whole_document_questions(self):
        for question in ("what is teh major content of thsi whole pdf", "Summarize this PDF",
                         "give me a summary", "What is this document about?", "what is this about",
                         "main points of the handbook",
                         "what is teh major content of thsi whole pdf  in malayalm"):
            self.assertTrue(is_overview(question), question)

    def test_specific_questions(self):
        for question in ("what is nepotism?", "Summarize the leave policy",
                         "summary of the disciplinary process in the handbook",
                         "what are the main points of overtime pay?", "what is this policy about leave?"):
            self.assertFalse(is_overview(question), question)


if __name__ == "__main__":
    unittest.main()
