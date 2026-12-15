"""Checks for the PlainKit mitmproxy package against a test install.

python tools/mitmproxy_test.py web <web-password>
python tools/mitmproxy_test.py proxy <user> <password> [ca.pem]   (user "-" = no login)
python tools/mitmproxy_test.py flows <web-password>
"""
import http.cookiejar
import json
import ssl
import sys
import urllib.error
import urllib.request

HOST = "172.21.78.227"
WEB = f"http://{HOST}:18159"
PROXY = f"{HOST}:18160"


def get(op, url, headers=None):
    req = urllib.request.Request(url, headers=headers or {})
    try:
        r = op.open(req, timeout=20)
        return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()
    except Exception as e:  # noqa: BLE001
        return type(e).__name__, str(e).encode()[:200]


def web(pw):
    jar = http.cookiejar.CookieJar()
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    st, body = get(op, WEB + "/")
    print("no login:", st, b"password" in body.lower())
    print("flows no login:", get(op, WEB + "/flows")[0])
    print("wrong token:", get(op, WEB + "/?token=wrong-password-123")[0])
    print("bearer wrong:", get(op, WEB + "/flows", {"Authorization": "Bearer nope"})[0])
    st, _ = get(op, WEB + "/?token=" + urllib.request.quote(pw))
    print("right token:", st, "cookies", [c.name for c in jar])
    print("flows with cookie:", get(op, WEB + "/flows")[0])
    return op


def proxy(user, pw, ca=None):
    for label, u, p in [("no auth", None, None), ("wrong", user, "wrong-password-1"), ("right", user, pw)]:
        if user == "-" and label != "no auth":
            continue
        handlers = [urllib.request.ProxyHandler({"http": f"http://{PROXY}", "https": f"http://{PROXY}"})]
        hdr = {}
        if u:
            import base64
            hdr["Proxy-Authorization"] = "Basic " + base64.b64encode(f"{u}:{p}".encode()).decode()
        op = urllib.request.build_opener(*handlers)
        st, body = get(op, "http://example.com/", hdr)
        print(f"http {label}:", st, body[:60])
    if ca:
        import http.client
        import base64
        for label, ctx in [("with CA", ssl.create_default_context(cafile=ca)), ("without CA", ssl.create_default_context())]:
            c = http.client.HTTPSConnection(HOST, 18160, context=ctx, timeout=20)
            h = {}
            if user != "-":
                h["Proxy-Authorization"] = "Basic " + base64.b64encode(f"{user}:{pw}".encode()).decode()
            c.set_tunnel("example.com", 443, headers=h)
            try:
                c.request("GET", "/")
                r = c.getresponse()
                print(f"https {label}:", r.status, r.read()[:40])
            except Exception as e:  # noqa: BLE001
                print(f"https {label}:", type(e).__name__, str(e)[:120])


def flows(pw):
    op = urllib.request.build_opener()
    st, body = get(op, WEB + "/flows", {"Authorization": "Bearer " + pw})
    data = json.loads(body) if st == 200 else []
    print("flows:", st, len(data), [f["request"]["host"] + f["request"]["path"] for f in data][-12:])


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "web":
        web(sys.argv[2])
    elif cmd == "proxy":
        proxy(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None)
    elif cmd == "flows":
        flows(sys.argv[2])
