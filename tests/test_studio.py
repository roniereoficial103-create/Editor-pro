import unittest
from unittest.mock import patch

import studio


class StudioTests(unittest.TestCase):
    def test_page_uses_approved_static_editorial_style(self):
        self.assertIn("preto", studio.PAGE.lower())
        self.assertIn("motion e animações permanecem desligados", studio.PAGE.lower())
        self.assertIn("INICIAR EDIÇÃO", studio.PAGE)

    def test_server_refuses_non_local_host(self):
        with patch("sys.argv", ["studio.py", "--host", "0.0.0.0"]):
            with self.assertRaises(SystemExit):
                studio.main()


if __name__ == "__main__":
    unittest.main()
