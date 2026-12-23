import unittest

from app.filename import safe_upload_filename


class SafeUploadFilenameTests(unittest.TestCase):
    def test_strips_parent_directories(self):
        self.assertEqual(safe_upload_filename("../../outside.pdf"), "outside.pdf")

    def test_handles_windows_path_separators(self):
        self.assertEqual(safe_upload_filename(r"C:\\Users\\someone\\report.pdf"), "report.pdf")

    def test_empty_name_stays_empty_for_route_validation(self):
        self.assertEqual(safe_upload_filename(None), "")
        self.assertEqual(safe_upload_filename(""), "")


if __name__ == "__main__":
    unittest.main()
