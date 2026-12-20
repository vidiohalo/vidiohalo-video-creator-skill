---
name: vidiohalo-video-creator
description: Create Vidiohalo Talking Video jobs and Viral Remake jobs, select or upload Vidiohalo assets, check remaining points, and check task status. Use for the Vidiohalo Agent API on Global or CN. For a user-requested direct model API experiment, follow the named provider's workflow.
---

# Vidiohalo Video Creator

Create a Vidiohalo task by collecting intent conversationally, then calling `scripts/vidiohalo.py`. Read [references/api.md](references/api.md) only when exact fields, platform values, or error behavior are needed.

## Choose the connection

When the user selects the WorkBuddy marketplace integration in China, use its authorized Vidiohalo connector and the tools visible in that session. If the WeChat mini program cannot complete sign-in, connect in the standalone WorkBuddy app or on desktop with the same account and return to the mini program. Resume with a read-only balance check. Never request an OTP, password or token in chat. Keep the request IDs of accepted jobs and confirm before any new paid action.

This repository's Python client uses the separate Agent API. Use it for an Agent Key workflow. A WorkBuddy connection does not supply an Agent Key. Do not change regions or authentication methods to work around a missing permission.

## Authentication

Require a Vidiohalo account and `VIDIOHALO_AGENT_KEY` in the environment. Free and paid accounts can create and use Agent Keys. If the key is missing, direct the user to **Vidiohalo → 个人中心 → Agent** to create a Key, then ask them to configure it as an environment variable. Never ask the user to paste the Key into chat, print it, store it in files, or place it in command arguments.

Use the site where the user created their key and assets. The client defaults to CN at `https://vidiohalo.com/api`. For Global, set `VIDIOHALO_API_BASE_URL=https://videohalo.ai/api` for the invocation. If the request includes a Vidiohalo job link, use its site. Keep the same site for asset lookup, creation, and status.

## Remaining points

When asked for remaining points, account balance, or whether points are held by running jobs, run:

```bash
python3 scripts/vidiohalo.py balance
```

This does not create a task or charge points. Report `available_points` as spendable points and `held_points` separately as reserved for running work; do not add held points to the available balance. The response also includes plan/top-up balances and expiry dates. Values are already in points, not internal subunits. Query the site owning the key; CN and Global balances are separate. Do not infer how many seconds can be generated without a current quote. A balance-only request needs no creation details or billable confirmation. If the key fails, report the authentication error without trying another account.

## Conversation flow

1. Determine whether the user wants `oneclick` (一键口播) or `remake` (爆款复刻).
2. Collect only missing required information.
3. Resolve materials:
   - Run `list-assets` to reuse existing Vidiohalo assets.
   - For a local file, first confirm the user owns or is authorized to use it, then run `upload --rights-confirmed`.
4. Summarize the script or instructions, references, output settings, and what the submission starts. Explain that work uses the account's points and plan limits. Confirm before a billable submission unless the user already explicitly approved that exact action.
5. Submit once. For both workflows, generate a fresh UUID before submitting, pass it with `--request-id`, keep the request ID and reuse it with the same parameters if the outcome is unknown. Use the returned task ID to check progress.
6. Return the task ID, current status, and full Vidiohalo detail URL. Use `status` for updates. If a job is waiting for credits or a user action, report the action instead of continuing to poll.

## One-click talking video

Require:

- Complete spoken script.
- At least one person image asset ID returned by this site’s asset list or upload.

CN and Global talking videos support portrait `9:16` (default), landscape `16:9` and square `1:1`. Offer `480P`, `720P` (CLI default) or `1080P`. Built-in presenters support all three. The 1080P option requires Pro or Business. For uploaded 1080P presenter images, require at least 900 pixels on the shorter side and recommend 1080 or more. Keep the requested quality unless the user approves a change.

Presenter footage and B-roll are generated together. Count each generated segment once, rounding its duration up to whole seconds. Local timing adjustments and any required lip-sync repair carry no extra charge. Use the service quote for the actual reservation.

Ask optionally for the preferred voice, product images, B-roll and speech speed. For a known stock or ready cloned voice ID from the same site, pass `--voice-id`. A raw `--voice` asset is a timbre reference.

The Agent API derives timing from TTS. If the user wants to use a complete recording or an exact confirmed TTS soundtrack, send them to the same site's Talking Video page to use that workflow. The Agent API accepts a script and voice references and has no fields to attach the confirmed soundtrack or its optional caption calibration script.

Keep the user's spoken wording intact. Natural sentence and clause boundaries help the service plan clips. Let the service choose boundaries within its duration limit. If an original-audio job reports a sync issue, check its existing job page. Eligible clips can be split and recovered automatically. If the page asks for a retry, use the clip-level action there to preserve successful clips.

Example:

```bash
REQUEST_ID="$(python3 -c 'import uuid; print(uuid.uuid4())')"
python3 scripts/vidiohalo.py create-oneclick \
  --request-id "$REQUEST_ID" \
  --script "完整口播文案" \
  --person asset_123 \
  --voice asset_456 \
  --resolution 720P \
  --aspect-ratio 9:16
```

## Viral remake

Capture the original instructions in full. Specify what to preserve and change, including the person and product reference order, verified product facts, changes to dialogue, target language and any duration requirements. Use authorized assets or a public direct video URL. Resolve social links on the website.

Select `--resolution 480P`, `720P` (default) or `1080P` (Pro or Business). Use the source aspect ratio unless the user requests a specific format. The director can edit visuals while preserving dialogue and actions, or stage a new performance when dialogue, language or movement changes. Edited shots bill one rounded input second and one output second per source second, rounding each shot up. New performances bill generated time only. Reused footage and graphics carry no video generation charge.

Explain the source analysis charge and any separate social link fee before submitting. After approval, start analysis only. Use the same request ID for retries of the same submission. The user reviews the plan and generation quote on the detail page before confirming generation.

```bash
python3 scripts/vidiohalo.py create-remake --requirements "Keep the presenter and opening. Adapt the script for the new product." --product PRODUCT_ID --source-asset VIDEO_ID --confirm-points --request-id REQUEST_ID
python3 scripts/vidiohalo.py status TASK_ID
```

## Promo tutorials and delivery

Use `scripts/creative_plan.py` for offline tutorial briefs. Choose vh01 (second product angle), vh02 (customer question), vh03 (fix one shot), vh04 (compare revisions), vh05 (presenter change) or vh06 (localization), a language (zh/en), a platform and a unique sequence number. For example, `python3 scripts/creative_plan.py vh01 --language zh --platform douyin --sequence 1` prints an editable JSON plan. The visuals are directions. Real comparison footage, prices and product claims must be checked before use.

Use `scripts/produce_plan.py --site cn review PLAN.json --person ASSET_ID --resolution 720P` to show the exact talking-video request without sending anything. Verify the selected site's assets, rights, cost and account limits with the user. Only after explicit approval of that request and charge may you replace review with submit and add the matching --approval digest, --rights-confirmed and --confirm-points. The digest detects changes and is not an authorization or a price lock. Keep the plan request ID for identical retries. Start a fresh plan for a new request.

For an approved creation, `scripts/produce_plan.py --site cn status JOB_ID --polls 30 --save result.mp4` collects the account's finished captioned talking video. Choose the same site as the job. The API streams the MP4 without returning a signed link. Do not submit another job if the video is still queued or requires action. This workflow does not submit remake footage or post to social platforms.
