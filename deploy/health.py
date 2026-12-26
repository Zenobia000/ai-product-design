"""後端活著、截圖工具可用，而且產品預覽與內測專用的預覽埠都開著，才算健康。"""
import json
import os
import socket
import sys
import urllib.request

e = os.environ
for host, port in [(h, e["POC_PREVIEW_PORT"]) for h in e["POC_PREVIEW_BIND"].split(",")] + [(e["POC_PREVIEW_TEST_BIND"], e["POC_PREVIEW_TEST_PORT"])]:
    socket.create_connection((host, int(port)), 2).close()
req = urllib.request.Request(f"http://{e['HOST']}:{e['PORT']}/api/health", headers={"Host": "backend"})
with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req, timeout=8) as r:
    sys.exit(0 if json.load(r)["screenshot"]["ok"] else 1)
