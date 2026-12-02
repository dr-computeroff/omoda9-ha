#!/usr/bin/env python3
"""Получение первичного OAuth2 PKCE токена для российского контура Omoda / Jaecoo (Ory Hydra)."""
import base64
import hashlib
import json
import os
import ssl
import urllib.parse
import urllib.request
import webbrowser

HOST_IDP = ".".join(["prod-idp", "omoda", "dev"])
HOST_APP = ".".join(["app", "omoda", "dev"])
AUTH_URL = f"https://{HOST_IDP}/oauth2/auth"
TOKEN_URL = f"https://{HOST_IDP}/oauth2/token"
REDIRECT_URI = f"https://{HOST_APP}/auth"
CLIENT_ID = "4d0cb62a-8158-4420-936a-3dcc0db38233"


def main() -> None:
    verifier = base64.urlsafe_b64encode(os.urandom(32)).rstrip(b"=").decode()
    challenge = base64.urlsafe_b64encode(
        hashlib.sha256(verifier.encode()).digest()
    ).rstrip(b"=").decode()
    state = base64.urlsafe_b64encode(os.urandom(16)).rstrip(b"=").decode()

    params = {
        "client_id": CLIENT_ID,
        "redirect_uri": REDIRECT_URI,
        "response_type": "code",
        "scope": "openid offline_access",
        "audience": "ua.mobile.omoda.ru",
        "code_challenge": challenge,
        "code_challenge_method": "S256",
        "state": state,
    }
    url = AUTH_URL + "?" + urllib.parse.urlencode(params)
    print("Откройте ссылку в браузере (если не открылась автоматически):\n")
    print(url)
    webbrowser.open(url)

    cb = input("\nПосле входа по SMS вставьте полный URL из адресной строки браузера: ").strip()
    parsed = urllib.parse.urlparse(cb)
    code = urllib.parse.parse_qs(parsed.query)["code"][0]

    data = urllib.parse.urlencode(
        {
            "grant_type": "authorization_code",
            "client_id": CLIENT_ID,
            "redirect_uri": REDIRECT_URI,
            "code": code,
            "code_verifier": verifier,
        }
    ).encode()

    req = urllib.request.Request(TOKEN_URL, data=data)
    ctx = ssl._create_unverified_context()
    with urllib.request.urlopen(req, context=ctx, timeout=20) as resp:
        token_data = json.loads(resp.read().decode())

    out_path = os.path.expanduser("~/Desktop/chery_connect_pending_token.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(token_data, f, indent=2)

    print(f"\n✅ Готово! Файл сохранён: {out_path}")
    print("Скопируйте его в папку конфигурации Home Assistant (/config/chery_connect_pending_token.json).")


if __name__ == "__main__":
    main()
