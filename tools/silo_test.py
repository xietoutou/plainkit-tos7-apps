"""Silo functional test via LAN IP.
Usage: silo_test.py <step> <outdir> <password-file>
Steps:
  ui     (Playwright) sign in to the web console, create bucket "nas-backup", upload a file, screenshots
  s3     (boto3) S3 API from another machine: list buckets, put/get/delete an object, presigned URL
  check  (boto3) after reinstall: the uploaded objects are still there
"""
import os, sys, time

HOST = "172.21.78.227"
CONSOLE, S3 = f"http://{HOST}:19001", f"http://{HOST}:19000"
step, out, pwfile = sys.argv[1], sys.argv[2], sys.argv[3]
PW = open(pwfile).read().strip()
os.makedirs(out, exist_ok=True)


def s3client():
    import boto3
    from botocore.config import Config
    return boto3.client("s3", endpoint_url=S3, aws_access_key_id="admin", aws_secret_access_key=PW,
                        region_name="us-east-1", config=Config(signature_version="s3v4"))


if step == "ui":
    from playwright.sync_api import sync_playwright
    sample = os.path.join(out, "hello-from-nas.txt")
    with open(sample, "w") as f:
        f.write("Silo on TOS 7 works\n")
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, locale="en-US")
        pg = ctx.new_page()
        pg.goto(CONSOLE + "/login", wait_until="networkidle"); time.sleep(2)
        pg.screenshot(path=f"{out}/01-login.png")
        ins = pg.locator("input:visible")
        ins.nth(0).fill("admin"); ins.nth(1).fill(PW)
        pg.keyboard.press("Enter")
        pg.wait_for_url(lambda u: "/login" not in u, timeout=20000); time.sleep(3)
        print("logged in ->", pg.url)
        pg.screenshot(path=f"{out}/02-overview.png")
        pg.get_by_role("button", name="Create bucket").first.click(); time.sleep(2)
        form = pg.locator("form").first
        form.locator("input:visible").first.fill("nas-backup")
        btn = form.get_by_role("button", name="Create Bucket"); time.sleep(1)
        if btn.is_enabled():
            pg.screenshot(path=f"{out}/03-create-bucket.png")
            btn.click(); time.sleep(3)
        print("after create ->", pg.url)
        if "/browser/" not in pg.url:  # bucket already existed (re-run)
            pg.goto(CONSOLE + "/browser/nas-backup", wait_until="networkidle"); time.sleep(2)
        pg.get_by_role("button", name="Upload").first.click(); time.sleep(1)
        items = pg.get_by_role("menuitem")
        print("upload menu:", items.all_inner_texts())
        with pg.expect_file_chooser() as fc:
            items.filter(has_text="File").first.click()
        fc.value.set_files(sample)
        time.sleep(4)
        pg.keyboard.press("Escape"); time.sleep(1)
        pg.reload(wait_until="networkidle"); time.sleep(2)
        body = pg.locator("main").first.inner_text()
        print("file listed:", "hello-from-nas.txt" in body)
        pg.screenshot(path=f"{out}/04-bucket.png")
        b.close()

if step == "s3":
    import urllib.request
    c = s3client()
    print("buckets:", [x["Name"] for x in c.list_buckets()["Buckets"]])
    print("objects in nas-backup:", [o["Key"] for o in c.list_objects_v2(Bucket="nas-backup").get("Contents", [])])
    c.put_object(Bucket="nas-backup", Key="api/test.txt", Body=b"written through the S3 API")
    got = c.get_object(Bucket="nas-backup", Key="api/test.txt")["Body"].read()
    print("get:", got)
    url = c.generate_presigned_url("get_object", Params={"Bucket": "nas-backup", "Key": "hello-from-nas.txt"}, ExpiresIn=300)
    print("presigned get:", urllib.request.urlopen(url, timeout=10).read())
    c.put_object(Bucket="nas-backup", Key="api/tmp.txt", Body=b"x")
    c.delete_object(Bucket="nas-backup", Key="api/tmp.txt")
    print("after delete:", sorted(o["Key"] for o in c.list_objects_v2(Bucket="nas-backup")["Contents"]))
    try:
        s3 = __import__("boto3").client("s3", endpoint_url=S3, aws_access_key_id="admin",
                                        aws_secret_access_key="wrong-password", region_name="us-east-1")
        s3.list_buckets(); print("WRONG PASSWORD ACCEPTED")
    except Exception as e:
        print("wrong password rejected:", type(e).__name__, str(e)[:80])

if step == "check":
    c = s3client()
    print("objects after reinstall:", sorted(o["Key"] for o in c.list_objects_v2(Bucket="nas-backup")["Contents"]))
    print("get:", c.get_object(Bucket="nas-backup", Key="api/test.txt")["Body"].read())
