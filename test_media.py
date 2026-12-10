import os,tempfile,unittest
from unittest.mock import patch
import app as module
class MediaTests(unittest.TestCase):
    def test_media_allowlist(self):
        with tempfile.TemporaryDirectory() as tmp:
            os.mkdir(os.path.join(tmp,"media"))
            for name in ("password-fr.webm","recovery-ar.vtt"):
                with open(os.path.join(tmp,"media",name),"wb") as f:f.write(b"test media fixture")
            with patch.object(module,"BASE_DIR",tmp):
                client=module.app.test_client()
                for name in ("password-fr.webm","recovery-ar.vtt"):
                    r=client.get("/media/"+name);self.assertEqual(r.status_code,200);r.close()
                for name in ("password-frXwebm","secret.db","unknown-fr.webm","password-en.webm"):
                    self.assertEqual(client.get("/media/"+name).status_code,404)
