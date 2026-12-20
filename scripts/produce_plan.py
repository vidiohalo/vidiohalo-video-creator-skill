"""Review locally, submit one approved talking video, then collect a finished MP4."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
import time
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener

import vidiohalo

SITES = {"cn": "https://vidiohalo.com/api", "global": "https://videohalo.ai/api"}
ID = re.compile(r"[a-zA-Z0-9_-]{1,128}")
VOICE = {
    "cn": re.compile(r"(?:minimax:[A-Za-z0-9_() -]+|(?:clone|design):[A-Za-z0-9_-]+|zh_[A-Za-z0-9_]+)"),
    "global": re.compile(r"(?:eleven|clone):[A-Za-z0-9_-]+"),
}


def brief(plan, person, site, voice=None, resolution="720P", aspect_ratio="9:16"):
    if aspect_ratio not in vidiohalo.TALK_RATIOS:
        raise ValueError("Choose 9:16, 16:9 or 1:1")
    if resolution not in vidiohalo.RESOLUTIONS:
        raise ValueError("Choose 480P, 720P or 1080P")
    if not ID.fullmatch(person) or (voice is not None and (
        len(voice) > 128 or voice != voice.strip() or not VOICE[site].fullmatch(voice)
    )):
        raise ValueError("Use reviewed asset and voice IDs from this site")
    if not re.fullmatch(r"[a-zA-Z0-9_-]{16,128}", plan["request_id"]):
        raise ValueError("Invalid request ID")
    if not plan["shots"] or not all(s["line"].strip() and s["visual"].strip() for s in plan["shots"]):
        raise ValueError("Every shot needs a line and a visual")
    payload = {
        "workflow": "oneclick", "aspect_ratio": aspect_ratio, "resolution": resolution,
        "person_asset_ids": [person],
        "script": (" " if plan["language"] == "en" else "").join(s["line"].strip() for s in plan["shots"]),
        "requirements": "\n".join(f"{i}. {s['visual']}" for i, s in enumerate(plan["shots"], 1)),
    }
    if voice:
        payload["tts_speaker"] = voice
    reviewed = {"site": site, "request_id": plan["request_id"], "payload": payload}
    canonical = json.dumps(reviewed, ensure_ascii=False, sort_keys=True).encode()
    reviewed["approval"] = hashlib.sha256(canonical).hexdigest()[:20]
    return reviewed


def submit(reviewed, approval, *, rights_confirmed, confirm_points):
    if not rights_confirmed or not confirm_points or not approval or approval != reviewed["approval"]:
        raise ValueError("Review changed or missing explicit rights and points approval")
    if vidiohalo.config()[0] != SITES[reviewed["site"]]:
        raise ValueError("Configured site differs from the reviewed site")
    return vidiohalo.request_json("POST", "/agent/v1/creations", reviewed["payload"], request_id=reviewed["request_id"])


class SameSiteOnly(HTTPRedirectHandler):
    # A bearer header must never follow a storage, CDN or login redirect.
    def redirect_request(self, *args, **kwargs):
        return None


def download(job, target):
    if not ID.fullmatch(job):
        raise ValueError("Invalid job ID")
    base, key = vidiohalo.config()
    if base not in SITES.values():
        raise ValueError("Unrecognized site")
    req = Request(f"{base}/agent/v1/creations/{job}/video", headers={"Authorization": f"Bearer {key}"})
    if target.exists():
        raise FileExistsError(target)
    with build_opener(SameSiteOnly()).open(req, timeout=120) as response:
        if response.headers.get_content_type() != "video/mp4":
            raise ValueError("Unexpected response format")
        with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as tmp:
            try:
                while chunk := response.read(1024 * 1024):
                    tmp.write(chunk)
                size = tmp.tell()
                if not size or size != int(response.headers.get("Content-Length", size)):
                    raise ValueError("Incomplete video")
                tmp.flush()
                # Reserve the destination exclusively, including on exFAT volumes
                # where hard links are unavailable. Replace only our own empty file.
                with target.open("xb"):
                    pass
                try:
                    os.replace(tmp.name, target)
                except OSError:
                    target.unlink(missing_ok=True)
                    raise
            finally:
                Path(tmp.name).unlink(missing_ok=True)


def report(site, result):
    job = result["id"]
    if not ID.fullmatch(job):
        raise ValueError("Invalid job ID")
    print(json.dumps({"site": site, "id": job, "status": result["status"],
                      "detail": SITES[site].removesuffix("/api") + "/jobs/" + job}), flush=True)


def collect(site, job, target, polls):
    if not ID.fullmatch(job) or not job.startswith("job_") or not 1 <= polls <= 120:
        raise ValueError("Expected a talking-video job ID and 1–120 polls")
    if vidiohalo.config()[0] != SITES[site]:
        raise ValueError("Site mismatch")
    for attempt in range(polls):
        if attempt:
            time.sleep(30)
        result = vidiohalo.request_json("GET", f"/agent/v1/creations/{job}")
        if result["id"] != job:
            raise ValueError("Job mismatch")
        report(site, result)
        status = result["status"]
        if status == "completed":
            if target:
                download(job, target)
            return 0
        if status in ("failed", "canceled", "awaiting_quota", "awaiting_person_verification") or result.get("requires_action"):
            return 2
    return 3


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--site", choices=SITES, required=True)
    sub = p.add_subparsers(dest="step", required=True)
    for mode in ["review", "submit"]:
        action = sub.add_parser(mode)
        action.add_argument("file", type=Path)
        action.add_argument("--person", required=True)
        action.add_argument("--voice")
        action.add_argument("--aspect-ratio", choices=vidiohalo.TALK_RATIOS, default="9:16")
        action.add_argument("--resolution", type=str.upper, choices=vidiohalo.RESOLUTIONS, default="720P")
        if mode == "submit":
            action.add_argument("--approval", required=True)
            action.add_argument("--rights-confirmed", action="store_true", required=True)
            action.add_argument("--confirm-points", action="store_true", required=True)
    status = sub.add_parser("status")
    status.add_argument("job")
    status.add_argument("--polls", type=int, default=1)
    status.add_argument("--save", type=Path)
    args = p.parse_args()
    try:
        if args.step == "status":
            return collect(args.site, args.job, args.save, args.polls)
        reviewed = brief(json.loads(args.file.read_text(encoding="utf-8")), args.person, args.site, args.voice, args.resolution, args.aspect_ratio)
        if args.step == "review":
            print(json.dumps(reviewed, ensure_ascii=False, indent=2))
            return 0
        result = submit(reviewed, args.approval, rights_confirmed=args.rights_confirmed, confirm_points=args.confirm_points)
        report(args.site, result)
        return 0
    except (OSError, ValueError, TypeError, KeyError, IndexError, AttributeError, SystemExit) as error:
        detail = f"HTTP {error.code}" if isinstance(error, HTTPError) else type(error).__name__
        if isinstance(error, SystemExit):
            match = re.match(r"Vidiohalo API error (\d+)", str(error))
            detail = f"HTTP {match[1]}" if match else "check site, connection and Agent Key"
        p.exit(1, f"{args.step} failed ({detail}). Verify job status before any retry.\n")


if __name__ == "__main__":
    raise SystemExit(main())
