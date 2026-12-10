import tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import build_distribution as b
from zipfile import ZipFile
class DistributionTests(unittest.TestCase):
    def test_clean_archive(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/"media").mkdir()
            for name in b.FILES:(root/name).write_text("fixture")
            for topic in ("password","phishing","recovery"):
                for lang in ("fr","ar"):
                    for ext in ("webm","vtt"):(root/"media"/f"{topic}-{lang}.{ext}").write_text("fixture")
            (root/".env").write_text("not included");(root/"accounts.db").write_text("not included")
            with patch.object(b,"ROOT",root):b.main()
            with ZipFile(root/"dist/WIQAYA-Next.zip") as z:
                names=z.namelist();self.assertEqual(len(names),len(b.FILES)+12);self.assertNotIn("WIQAYA/.env",names);self.assertNotIn("WIQAYA/accounts.db",names)
