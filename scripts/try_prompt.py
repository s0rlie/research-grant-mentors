"""Send one message to a grant mentor several times and compare the replies.

A language model does not give the same reply twice. Run this script before and
after you change a mentor prompt, and read what stays the same and what varies.

    python scripts/try_prompt.py

The script asks for everything it needs: the mentor, the model, the message and
your API key. It needs Python 3.8 or later and no other packages. It works with
any service that has an OpenAI-compatible API. The default is NTNU's service,
which needs NTNU's network or VPN: https://www.hpc.ntnu.no/idun/documentation/

Your API key
    The script asks for the key with hidden typing. If you say yes, it saves the
    key in Windows Credential Manager, or in the Linux keyring when the program
    `secret-tool` is installed. It never writes the key to a file. You can also
    set the environment variable LLM_API_KEY. To delete a saved key:
    python scripts/try_prompt.py --forget-key

The replies
    The script saves the replies in one text file in the folder `reports`. Git
    ignores that folder. Do not send personal data or confidential text.
"""
import argparse
import concurrent.futures
import ctypes
import datetime
import getpass
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import warnings
from pathlib import Path

DEFAULT_URL = "https://llm.hpc.ntnu.no/v1"
START, END = "# SYSTEM PROMPT — START", "# SYSTEM PROMPT — END"
APP = "research-grant-mentors"
AT_ONCE = 5      # conversations at the same time
TIMEOUT = 900    # seconds; models that reason first can be slow


class Problem(Exception):
    """An error to show to the user without a traceback."""


# ------------------------------------------------------------------ API key
# The key is saved per host, so a key is never sent to a different service.

class CREDENTIAL(ctypes.Structure):
    _fields_ = [("Flags", ctypes.c_uint32), ("Type", ctypes.c_uint32),
                ("TargetName", ctypes.c_wchar_p), ("Comment", ctypes.c_wchar_p),
                ("LastWritten", ctypes.c_uint32 * 2), ("CredentialBlobSize", ctypes.c_uint32),
                ("CredentialBlob", ctypes.c_void_p), ("Persist", ctypes.c_uint32),
                ("AttributeCount", ctypes.c_uint32), ("Attributes", ctypes.c_void_p),
                ("TargetAlias", ctypes.c_wchar_p), ("UserName", ctypes.c_wchar_p)]


GENERIC, THIS_COMPUTER_ONLY = 1, 2


def key_store():
    """Return the name of the password store on this computer, or None."""
    if os.name == "nt":
        return "Windows Credential Manager"
    if sys.platform.startswith("linux") and shutil.which("secret-tool"):
        return "the Linux keyring"
    return None


def secret_tool(action, host, *options, **kwargs):
    return subprocess.run(["secret-tool", action, *options, "service", APP, "host", host],
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                          universal_newlines=True, **kwargs)


def load_key(host):
    if os.name == "nt":
        api = ctypes.WinDLL("advapi32")
        found = ctypes.POINTER(CREDENTIAL)()
        if not api.CredReadW(ctypes.c_wchar_p(f"{APP}:{host}"), GENERIC, 0, ctypes.byref(found)):
            return None
        try:
            item = found.contents
            return ctypes.string_at(item.CredentialBlob, item.CredentialBlobSize).decode("utf-8")
        finally:
            api.CredFree(found)
    if key_store():
        return secret_tool("lookup", host).stdout.strip() or None
    return None


def save_key(host, key):
    if os.name == "nt":
        blob = key.encode("utf-8")
        buffer = ctypes.create_string_buffer(blob, len(blob))
        item = CREDENTIAL(Type=GENERIC, TargetName=f"{APP}:{host}", CredentialBlobSize=len(blob),
                          CredentialBlob=ctypes.cast(buffer, ctypes.c_void_p),
                          Persist=THIS_COMPUTER_ONLY, UserName=APP)
        return bool(ctypes.WinDLL("advapi32").CredWriteW(ctypes.byref(item), 0))
    return secret_tool("store", host, f"--label={APP}", input=key).returncode == 0


def forget_key(host):
    if os.name == "nt":
        return bool(ctypes.WinDLL("advapi32").CredDeleteW(ctypes.c_wchar_p(f"{APP}:{host}"), GENERIC, 0))
    return bool(key_store()) and secret_tool("clear", host).returncode == 0


def ask_key(host):
    print(f"\nAPI key for {host} (hidden while you type or paste):")
    with warnings.catch_warnings():
        warnings.simplefilter("error", getpass.GetPassWarning)
        try:
            key = getpass.getpass("> ").strip()
        except getpass.GetPassWarning:
            raise Problem("This terminal cannot hide the key. Use another terminal, or set LLM_API_KEY.")
    if not key:
        raise Problem("No key was given.")
    if not (key.isascii() and key.isprintable()) or " " in key:
        raise Problem("The key has characters that do not belong in a key. "
                      "If Ctrl+V did not work, try to paste with a right-click.")
    return key


# ------------------------------------------------------------------ API calls

class NoRedirect(urllib.request.HTTPRedirectHandler):
    """Do not follow redirects: Python would send the key to the new address."""
    def redirect_request(self, *args, **kwargs):
        return None


OPENER = urllib.request.build_opener(NoRedirect)


def check_url(url):
    parts = urllib.parse.urlsplit(url)
    local = parts.hostname in ("localhost", "127.0.0.1", "::1")
    if not parts.hostname or not (parts.scheme == "https" or (parts.scheme == "http" and local)):
        raise Problem("The API address must start with https://")
    if parts.username or parts.query:
        raise Problem("Do not put a user name or a key in the API address.")
    return url.rstrip("/"), parts.netloc.lower()


def call(url, key, body=None):
    """Return the JSON answer. Error texts from the server are not shown: they can contain parts of the key."""
    request = urllib.request.Request(
        url, data=None if body is None else json.dumps(body).encode("utf-8"),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    for attempt in range(4):
        try:
            with OPENER.open(request, timeout=TIMEOUT) as answer:
                return json.loads(answer.read().decode("utf-8"))
        except urllib.error.HTTPError as error:
            code = error.code
            error.close()
            if code in (429, 502, 503, 504) and attempt < 3:
                time.sleep(5 * 2 ** attempt)
                continue
            hint = {401: "the service did not accept the key",
                    403: "the key has no access to this",
                    400: "the service did not accept the request; the text may be too long for this model",
                    404: "not found; check the API address and the model name",
                    413: "the text is too long",
                    429: "too many requests; wait and try again"}.get(code, "the service could not answer")
            raise Problem(f"HTTP {code}: {hint}.")
        except (urllib.error.URLError, OSError):
            raise Problem("No connection, or no answer in time. NTNU's service needs NTNU's network or VPN.")
        except ValueError:
            raise Problem("The answer was not JSON. Check the API address.")


def get_models(base, key):
    data = call(base + "/models", key)
    try:
        return sorted({str(model["id"]) for model in data["data"]}, key=str.lower)
    except (KeyError, TypeError):
        raise Problem("The service did not return a list of models. Check the API address.")


def get_reply(base, key, model, system, message):
    """One separate conversation. Return the reply, or the reason why there is none."""
    started = time.time()
    result = {"text": "", "note": "", "served": model}
    try:
        data = call(base + "/chat/completions", key, {"model": model, "messages": [
            {"role": "system", "content": system}, {"role": "user", "content": message}]})
        choice = data["choices"][0]
        text = choice["message"].get("content") or ""
        result["text"] = re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()
        result["served"] = data.get("model") or model
        if choice.get("finish_reason") == "length":
            result["note"] = "The reply was cut off at the length limit."
        elif not result["text"]:
            result["note"] = "The reply was empty."
    except Problem as problem:
        result["note"] = f"No reply. {problem}"
    except (KeyError, IndexError, TypeError, AttributeError):
        result["note"] = "No reply. The answer had an unknown format."
    result["seconds"] = round(time.time() - started)
    return result


# ------------------------------------------------------------------ input

def find_mentors():
    """Return the folder and the mentor files: above the script first, then beside it."""
    here = Path(__file__).resolve().parent
    for folder in (here.parent, here):
        files = sorted(folder.glob("*-mentor.md"))
        if files:
            return folder, files
    return here, []


def read_text(path):
    try:
        return Path(path).read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError):
        raise Problem(f"Cannot read {path} as a UTF-8 text file.")


def load_system_prompt(path, today):
    text = read_text(path)
    if START in text and END in text:
        text = text.split(START, 1)[1].split(END, 1)[0].strip()
    return text.replace("{{current_date}}", today)


def choose(title, names):
    print(f"\n{title}")
    for number, name in enumerate(names, 1):
        print(f"  {number}. {name}")
    while True:
        answer = input("Number: ").strip()
        if answer.isdigit() and 1 <= int(answer) <= len(names):
            return int(answer) - 1
        print(f"Type a number from 1 to {len(names)}.")


def ask_message():
    print("\nMessage to the mentor, written as a researcher would write it.")
    print("Do not include personal data or confidential text.")
    print("Press Enter to start a new line. When the message is complete, type END on a new line and press Enter.")
    lines = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line.strip().upper() == "END":
            break
        lines.append(line)
    return "\n".join(lines).strip()


# ------------------------------------------------------------------ report

def write_report(folder, mentor, system, model, message, results, now):
    served = ", ".join(sorted({r["served"] for r in results}))
    line = "=" * 78
    parts = [line, "MENTOR REPLIES", line,
             f"Date:     {now:%Y-%m-%d %H:%M}",
             f"Mentor:   {mentor.name}",
             f"Version:  {hashlib.sha256(system.encode('utf-8')).hexdigest()[:12]} ({len(system):,} characters, date filled in)",
             f"Model:    {model}" + (f" (the service reports: {served})" if served != model else ""),
             "Settings: the service's defaults; each reply is a separate conversation",
             "", line, "MESSAGE", line, message]
    for number, result in enumerate(results, 1):
        parts += ["", line, f"REPLY {number} OF {len(results)}  ({len(result['text'].split())} words, {result['seconds']} seconds)", line]
        parts += [text for text in (result["note"], result["text"]) if text]
    folder.mkdir(exist_ok=True)
    short = re.sub(r"[^A-Za-z0-9.]+", "-", model.split("/")[-1]).strip("-.") or "model"
    path = folder / f"{now:%Y-%m-%d-%H%M%S}-{mentor.stem}-{short}.txt"
    path.write_text("\n".join(parts) + "\n", encoding="utf-8")
    return path


# ------------------------------------------------------------------ main

def run(args):
    base, host = check_url(args.url)
    if args.forget_key:
        print("The saved key is deleted." if forget_key(host) else "There was no saved key to delete.")
        return
    if not 1 <= args.runs <= 20:
        raise Problem("--runs must be from 1 to 20.")

    folder, mentors = find_mentors()
    if args.mentor:
        mentor = Path(args.mentor)
    elif mentors:
        mentor = mentors[choose("Which mentor?", [m.name for m in mentors])]
    else:
        raise Problem("No file named *-mentor.md was found. Give one with --mentor FILE.")
    now = datetime.datetime.now()
    system = load_system_prompt(mentor, now.strftime("%Y-%m-%d"))

    key, new = os.environ.get("LLM_API_KEY", "").strip(), False
    if not key:
        key = load_key(host)
        if key:
            print(f"\nUsing the key saved in {key_store()}.")
        else:
            key, new = ask_key(host), True
    try:
        models = get_models(base, key)
    except Problem as problem:
        if not new and "401" in str(problem):
            raise Problem(f"{problem} If the key is saved, delete it with --forget-key and run the script again.")
        raise
    if new and key_store() and input(f"The key works. Save it in {key_store()}? [y/N] ").strip().lower() in ("y", "yes"):
        print("Saved." if save_key(host, key) else "The key could not be saved. The script will ask again next time.")

    if args.model:
        model = args.model
    elif models:
        model = models[choose("Which model?", models)]
    else:
        raise Problem("The service lists no models for this key.")
    message = read_text(args.message).strip() if args.message else ask_message()
    if not message:
        raise Problem("The message is empty.")

    print(f"\nSending the message {args.runs} times to {model}. This can take some minutes.")
    with concurrent.futures.ThreadPoolExecutor(AT_ONCE) as pool:
        jobs = [pool.submit(get_reply, base, key, model, system, message) for _ in range(args.runs)]
        for count, job in enumerate(concurrent.futures.as_completed(jobs), 1):
            result = job.result()
            print(f"  {count} of {args.runs}: {result['note'] or str(len(result['text'].split())) + ' words'} ({result['seconds']} s)")
    results = [job.result() for job in jobs]
    if not any(r["text"] for r in results):
        raise Problem("No replies, so no report was saved.")
    print(f"\nReport: {write_report(folder / 'reports', mentor, system, model, message, results, now)}")


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--mentor", metavar="FILE", help="prompt file to test, for example your edited copy")
    parser.add_argument("--model", metavar="ID", help="model name, as the service lists it")
    parser.add_argument("--message", metavar="FILE", help="text file with the message")
    parser.add_argument("--runs", type=int, default=5, help="number of replies, 1 to 20 (default 5)")
    parser.add_argument("--url", default=os.environ.get("LLM_BASE_URL") or DEFAULT_URL,
                        help="API address, normally ending in /v1 (default: %(default)s)")
    parser.add_argument("--forget-key", action="store_true", help="delete the saved key and stop")
    try:
        run(parser.parse_args())
    except Problem as problem:
        sys.exit(f"\n{problem}")
    except (KeyboardInterrupt, EOFError):
        sys.exit("\nStopped.")


if __name__ == "__main__":
    main()
