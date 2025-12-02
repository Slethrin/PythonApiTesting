from fastapi import FastAPI, Request,Query
import requests
import uvicorn

app = FastAPI()


def proxyAPICallForTest(payload: dict):

    action = payload.get("action", "").capitalize()

    # ADD → just print payload
    if action == "Add":
        return {
            "message": "Payload received",
            "payload": payload
        }

    # CALL → perform the request
    elif action == "Call":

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

        # Auth
        auth = None
        if payload.get("auth") and payload["auth"].get("type") == "basic":
            auth = (
                payload["auth"].get("username"),
                payload["auth"].get("password")
            )

        # Bearer token
        if payload.get("bearer_token"):
            headers["Authorization"] = f"Bearer {payload['bearer_token']}"

        # Proxy
        proxies = payload.get("proxy", None)

        # Cert
        cert = None
        if payload.get("cert"):
            cert = (
                payload["cert"].get("cert_file"),
                payload["cert"].get("key_file")
            )

        # Files
        files = None
        if payload.get("files"):
            files = {k: open(v, "rb") for k, v in payload["files"].items()}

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

            # Close files
            if files:
                for f in files.values():
                    f.close()

            try:
                body = response.json()
            except ValueError:
                body = response.text

            return {
                "status_code": response.status_code,
                "body": body
            }

        except Exception as e:
            return {"error": str(e)}

    else:
        return {"error": "Invalid action — use 'Call' or 'Add'."}


def download_playlist(playlist_url, output_path="downloads"):
    # Create folder if not exists
    if not os.path.exists(output_path):
        os.makedirs(output_path)

    print(f"Fetching playlist...")
    playlist = Playlist(playlist_url)

    print(f"Found {len(playlist.video_urls)} videos.")
    
    for index, video_url in enumerate(playlist.video_urls, start=1):
        try:
            print(f"\n[{index}/{len(playlist.video_urls)}] Downloading: {video_url}")
            yt = YouTube(video_url)

            stream = yt.streams.get_highest_resolution()
            stream.download(output_path)

            print(f"Downloaded: {yt.title}")

        except Exception as e:
            print(f"Error downloading {video_url}: {e}")

    print("\nAll downloads completed!")

@app.post("/api/proxyAPICallForTest")
async def api_action(request: Request):
    payload = await request.json()
    return proxyAPICallForTest(payload)
    
@app.get("/api/download_playlist")
async def api_action(playlist_url: str = Query(...)):
    return download_playlist(playlist_url)

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000)



