import requests

def handle_api_action(payload: dict):
    """
    Handles an API action based on 'action' key.
    If action = 'Call' → makes the HTTP request.
    If action = 'Add' → prints the payload.
    """

    action = payload.get("action", "").capitalize()

    # If action is ADD → just print
    if action == "Add":
        print("Action = Add")
        print("Payload received:")
        print(payload)
        return {"message": "Payload printed", "payload": payload}

    # If action is CALL → perform API request
    elif action == "Call":
        print("Action = Call")

        # Extract request info
        url = payload.get("url")
        method = payload.get("method", "GET").upper()

        headers = payload.get("headers", {})
        params = payload.get("params", {})
        data = payload.get("data")
        json_body = payload.get("json")
        form = payload.get("form")
        timeout = payload.get("timeout", 30)
        cookies = payload.get("cookies", {})
        verify_ssl = payload.get("verify_ssl", True)
        allow_redirects = payload.get("allow_redirects", True)

        # Auth handling
        auth = None
        if payload.get("auth"):
            if payload["auth"].get("type") == "basic":
                auth = (
                    payload["auth"].get("username"),
                    payload["auth"].get("password")
                )

        # Bearer token auto-append
        bearer = payload.get("bearer_token")
        if bearer:
            headers["Authorization"] = f"Bearer {bearer}"

        # Proxy
        proxies = payload.get("proxy", None)

        # SSL certificates
        cert = None
        if payload.get("cert"):
            cert = (
                payload["cert"].get("cert_file"),
                payload["cert"].get("key_file")
            )

        # File upload (convert file path into a file stream)
        files = None
        if payload.get("files"):
            files = {
                key: open(path, "rb")
                for key, path in payload["files"].items()
            }

        try:
            response = requests.request(
                method=method,
                url=url,
                headers=headers,
                params=params,
                data=form if form else data,
                json=json_body,
                files=files,
                cookies=cookies,
                timeout=timeout,
                allow_redirects=allow_redirects,
                verify=verify_ssl,
                auth=auth,
                proxies=proxies,
                cert=cert
            )

            # Close file handlers if any
            if files:
                for f in files.values():
                    f.close()

            return {
                "status_code": response.status_code,
                "headers": dict(response.headers),
                "body": response.text
            }

        except Exception as e:
            return {"error": str(e)}

    else:
        return {"error": "Unknown action. Use 'Call' or 'Add'"}
