import os,tempfile,unittest
import app as module
H={"X-WIQAYA-Request":"1"}
class AccountTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.old=module.app.config["ACCOUNT_DB"];module.app.config["ACCOUNT_DB"]=os.path.join(self.tmp.name,"test.db");module.limits.clear();self.c=module.app.test_client()
    def tearDown(self):
        module.app.config["ACCOUNT_DB"]=self.old;self.tmp.cleanup()
    def post(self,path,body):return self.c.post("/api/account/"+path,json=body,headers=H)
    def register(self):
        r=self.post("register",{"alias":"student_1","password":"very-long-demo-password"});self.assertEqual(r.status_code,200);self.assertIn("HttpOnly",r.headers["Set-Cookie"]);self.assertIn("SameSite=Strict",r.headers["Set-Cookie"])
    def test_private_opt_in_and_scoring(self):
        self.register()
        self.assertEqual(self.c.get("/api/account/leaderboard").json["entries"],[])
        self.assertFalse(self.post("answer",{"lesson":"password","choice":1}).json["correct"])
        for _ in range(2):self.assertTrue(self.post("answer",{"lesson":"password","choice":0}).json["correct"])
        self.assertEqual(self.c.get("/api/account/me").json["account"]["points"],100)
        self.post("visibility",{"public":True})
        self.assertEqual(self.c.get("/api/account/leaderboard").json["entries"],[{"alias":"student_1","points":100}])
        self.post("visibility",{"public":False})
        self.assertEqual(self.c.get("/api/account/leaderboard").json["entries"],[])
    def test_logout_and_delete(self):
        self.register();self.post("logout",{});self.assertIsNone(self.c.get("/api/account/me").json["account"])
        self.assertEqual(self.post("login",{"alias":"student_1","password":"wrong"}).status_code,401)
        self.assertEqual(self.post("login",{"alias":"student_1","password":"very-long-demo-password"}).status_code,200)
        self.assertEqual(self.post("delete",{"password":"very-long-demo-password"}).status_code,200)
        self.assertIsNone(self.c.get("/api/account/me").json["account"])
    def test_cross_site_and_unauthorized(self):
        self.assertEqual(self.c.post("/api/account/register",json={}).status_code,403)
        self.assertEqual(self.post("answer",{"lesson":"password","choice":0}).status_code,401)
        self.assertEqual(self.post("register",{"alias":"bad alias","password":"short"}).status_code,400)

    def test_password_change_revokes_other_sessions(self):
        self.register()
        other=module.app.test_client()
        self.assertEqual(other.post("/api/account/login",json={"alias":"student_1","password":"very-long-demo-password"},headers=H).status_code,200)
        self.assertEqual(self.post("password",{"current_password":"wrong","new_password":"a-new-long-password"}).status_code,401)
        self.assertEqual(self.post("password",{"current_password":"very-long-demo-password","new_password":"a-new-long-password"}).status_code,200)
        self.assertIsNone(other.get("/api/account/me").json["account"])
        self.assertIsNotNone(self.c.get("/api/account/me").json["account"])
        self.post("logout",{})
        self.assertEqual(self.post("login",{"alias":"student_1","password":"very-long-demo-password"}).status_code,401)
        self.assertEqual(self.post("login",{"alias":"student_1","password":"a-new-long-password"}).status_code,200)
    def test_account_export_minimal(self):
        self.assertEqual(self.c.get("/api/account/export").status_code,401)
        self.register()
        self.post("answer",{"lesson":"password","choice":0})
        result=self.c.get("/api/account/export")
        self.assertEqual(result.status_code,200)
        self.assertEqual(result.json,{"alias":"student_1","public":False,"completed":["password"],"points":100})
        self.assertIn("attachment",result.headers["Content-Disposition"])
        self.assertEqual(result.headers["Cache-Control"],"no-store")
    def test_cross_site_header_rejected(self):
        result=self.c.post("/api/account/register",json={"alias":"student_1","password":"very-long-demo-password"},headers=dict(H,**{"Sec-Fetch-Site":"cross-site"}))
        self.assertEqual(result.status_code,403)
