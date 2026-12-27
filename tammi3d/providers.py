"""Image-capable adapters. Credentials stay in the chosen CLI or environment."""
import base64
import json
import http.client
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import urllib.error
import urllib.request
from urllib.parse import urlsplit

TIMEOUT = 420
LIMIT = 4 * 1024 * 1024
MODEL = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9._:/+-]{0,148}")


class ProviderError(RuntimeError):
    pass


def program(name):
    exe = shutil.which(name)
    if exe and Path(exe).suffix.lower() in (".cmd", ".bat", ".ps1"):
        # Don't expand untrusted arguments through a batch file.
        mod = {"codex": "@openai/codex/bin/codex.js",
               "claude": "@anthropic-ai/claude-code/cli.js"}[name]
        entry = Path(exe).parent / "node_modules" / mod
        node = shutil.which("node")
        return [node, str(entry)] if node and entry.is_file() else []
    return [exe] if exe else []


def setting(name, default=None):
    # Use just one custom endpoint family, never send a key to a different URL.
    prefix = "TAMMI3D_" if any(k.startswith("TAMMI3D_") and k[8:] in
                               ("API_KEY","BASE_URL","CUSTOM_MODEL") for k in os.environ) else "ORBIT_"
    return os.getenv(prefix+name, default)


def endpoint():
    url = setting("BASE_URL", "").rstrip("/")
    p = urlsplit(url)
    if not p.netloc or p.username or p.password or p.query or p.fragment:
        raise ProviderError("Set TAMMI3D_BASE_URL to a base URL including /v1.")
    local = p.hostname in ("localhost", "127.0.0.1", "::1")
    if p.scheme != "https" and not (local and p.scheme == "http"):
        raise ProviderError("Use HTTPS for remote providers.")
    return url, local


def installed_ollama():
    # Only localhost, without a proxy or remote catalog.
    conn = http.client.HTTPConnection("127.0.0.1",11434,timeout=.32)
    try:
        conn.request("GET","/api/tags")
        response = conn.getresponse()
        if response.status != 200:
            return []
        items = json.loads(response.read(1024*1024))["models"]
        return [m["name"] for m in items if not m.get("remote_model") and not m.get("remote_host")
                and "cloud" not in m["name"].lower() and MODEL.fullmatch(m["name"])]
    except (KeyError, OSError, ValueError, AttributeError, TypeError, http.client.HTTPException):
        return []
    finally:
        conn.close()


def providers():
    specs = []
    def register(key, label, default, ready, hint, remote=True):
        specs.append(dict(id=key, label=label, model=(setting("CUSTOM_MODEL",default) if key=="custom" else os.getenv("TAMMI3D_"+key.upper()+"_MODEL", os.getenv("ORBIT_"+key.upper()+"_MODEL", default))),
                          remote=remote, available=bool(ready), reason="" if ready else hint))
    register("codex", "Codex CLI", "", program("codex"), "Install Codex CLI and sign in with codex login.")
    register("claude", "Claude Code", "", program("claude"), "Install and sign in to Claude Code.")
    register("gemini", "Gemini API", "gemini-helium", os.getenv("GEMINI_API_KEY"), "Set GEMINI_API_KEY and restart.")
    register("openai", "OpenAI API", "gpt-5-mini", os.getenv("OPENAI_API_KEY"), "Set OPENAI_API_KEY and restart.")
    installed = installed_ollama()
    preferred = next((name for name in installed if re.search(r"(vision|llava|[-._]vl|[0-9]vl|gemma3|gemma4)",name,re.I)),None)
    register("ollama", "Ollama", preferred or (installed[0] if installed else "qwen2.5vl:7b"), installed,
             "Start Ollama locally, install a vision model and reload the page.", False)
    try:
        url, local = endpoint()
    except (ValueError, ProviderError):
        url, local = "", False
    register("custom", "OpenAI-compatible", "", url and setting("CUSTOM_MODEL"), "Set TAMMI3D_BASE_URL and TAMMI3D_CUSTOM_MODEL.", not local)
    return specs


def selection(key, model=""):
    p = next((s for s in providers() if s["id"] == key), None)
    if not p or not p["available"]:
        raise ProviderError(p["reason"] if p else "Unknown AI provider.")
    model = model.strip() or p["model"]
    if (model or key not in ("codex", "claude")) and not MODEL.fullmatch(model):
        raise ProviderError("Enter a vision-capable model ID.")
    if key == "ollama" and model not in installed_ollama():
        raise ProviderError("Select an installed local Ollama model.")
    return model


def invoke(command, message, cwd):
    # Keep the CLI away from the project directory. Its only inputs are the
    # prompt and the PNG(s). No task text or user-supplied filenames in argv.
    env = os.environ.copy()
    for key in ["ORBIT_API_KEY", "TAMMI3D_API_KEY", "GEMINI_API_KEY", "OPENAI_API_KEY", "ANTHROPIC_API_KEY",
                "GITHUB_TOKEN", "GH_TOKEN", "CLAUDECODE"]:
        env.pop(key, None)
    try:
        proc = subprocess.run(command, input=message.encode("utf8"), cwd=cwd,
                              env=env, capture_output=True, timeout=TIMEOUT,
                              creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except subprocess.TimeoutExpired:
        raise ProviderError("AI command timed out. Try a faster vision model.") from None
    if proc.returncode:
        # Do not forward stderr, which could include secrets or system paths.
        err = proc.stderr.lower()
        if b"limit" in err or b"quota" in err:
            raise ProviderError("AI usage or context limit reached.")
        raise ProviderError(f"AI CLI exited with status {proc.returncode}. Check its version, login and model.")
    return proc.stdout.decode("utf8", "replace")


def encode(path):
    return base64.b64encode(path.read_bytes()).decode("ascii")


def command_line(key, model, prompt, images):
    with tempfile.TemporaryDirectory(prefix="tammi3d-vision-") as folder:
        args = program(key)
        if not args:
            raise ProviderError("CLI unavailable.")
        if key == "codex":
            args += ["exec", "--ephemeral", "--skip-git-repo-check", "--ignore-user-config",
                     "--sandbox", "read-only", "--color", "never", "-c", "features.shell_tool=false",
                     "-c", "features.apps=false", "-c", "features.browser_use=false",
                     "-c", "model_reasoning_effort=\"medium\"", "-o", "out.txt"]
            if model:
                args += ["--model", model]
            for index, path in enumerate(images):
                name = f"view{index}.png"
                shutil.copyfile(path, Path(folder)/name)
                args += ["--image", name]
            invoke(args + ["-"], prompt, folder)
            out = Path(folder)/"out.txt"
            if not out.is_file() or out.stat().st_size > LIMIT:
                raise ProviderError("Codex returned no usable result.")
            return out.read_text("utf8")
        args += ["-p", "--input-format", "stream-json", "--output-format", "stream-json",
                 "--verbose", "--tools", "", "--strict-mcp-config", "--no-session-persistence",
                 "--max-turns", "1", "--setting-sources", ""]
        if model:
            args += ["--model", model]
        blocks = [{"type":"image", "source":{"type":"base64","media_type":"image/png","data":encode(p)}} for p in images]
        blocks.append({"type":"text","text":prompt})
        message = {"type":"user","message":{"role":"user","content":blocks}}
        log = invoke(args, json.dumps(message)+"\n", folder)
        for line in reversed(log.splitlines()):
            if line.startswith("{"):
                record = json.loads(line)
                if record.get("type") == "result" and not record.get("is_error"):
                    return record["result"]
        raise ProviderError("Claude Code did not return a result. Check the CLI login and model.")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def post(url, body, headers):
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                 headers={**headers, "Content-Type":"application/json"})
    try:
        handlers = [NoRedirect()]
        if urlsplit(url).hostname in {"localhost","127.0.0.1","::1"}:
            handlers.append(urllib.request.ProxyHandler({}))
        with urllib.request.build_opener(*handlers).open(req, timeout=TIMEOUT) as response:
            return json.loads(response.read(LIMIT))
    except urllib.error.HTTPError as e:
        raise ProviderError(f"Model HTTP {e.code}. Check the key, model and usage limits.") from None
    except (OSError, ValueError):
        raise ProviderError("AI endpoint unavailable or invalid response. Check your connection and model.") from None


def ask(key, model, prompt, images):
    model = selection(key, model)
    if key in ("codex", "claude"):
        return command_line(key, model, prompt, images)
    imgs = [encode(p) for p in images]
    try:
        if key == "gemini":
            if not re.fullmatch(r"[\w.-]+", model):
                raise ProviderError("Use a Gemini model ID without a path.")
            parts = [{"inline_data":{"mime_type":"image/png","data":v}} for v in imgs] + [{"text":prompt}]
            doc = post("https://generativelanguage.googleapis.com/v1beta/models/"+model+":generateContent",
                       {"contents":[{"role":"user","parts":parts}],
                        "generationConfig":{"responseMimeType":"application/json","maxOutputTokens":24576}},
                       {"x-goog-api-key":os.environ["GEMINI_API_KEY"]})
            return "".join(p["text"] for p in doc["candidates"][0]["content"]["parts"]
                           if "text" in p and not p.get("thought"))
        if key == "ollama":
            return post("http://127.0.0.1:11434/api/chat",
                        {"model":model,"stream":False,"format":"json",
                         "options":{"num_ctx":24576,"num_predict":12288},
                         "messages":[{"role":"user","content":prompt,"images":imgs}]}, {})["message"]["content"]
        custom = key == "custom"
        url = endpoint()[0] if custom else "https://api.openai.com/v1"
        api_key = setting("API_KEY") if custom else os.getenv("OPENAI_API_KEY")
        headers = {"Authorization":"Bearer "+api_key} if api_key else {}
        content = [{"type":"image_url","image_url":{"url":"data:image/png;base64,"+v}} for v in imgs]
        content.append({"type":"text","text":prompt})
        payload = {"model":model,"messages":[{"role":"user","content":content}]}
        if not custom:
            payload.update(max_completion_tokens=24576, response_format={"type":"json_object"})
        return post(url+"/chat/completions", payload, headers)["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError):
        raise ProviderError("The provider returned no recipe. Choose a multimodal model with JSON support.") from None
