---
name: vidiohalo-video-creator
description: Create Vidiohalo Talking Video jobs and Viral Remake jobs, select or upload Vidiohalo assets, check remaining points, and check task status. Use for the Vidiohalo Agent API on Global or CN. For a user-requested direct model API experiment, follow the named provider's workflow.
---

# Vidiohalo Video Creator

Create a Vidiohalo task by collecting intent conversationally, then calling `scripts/vidiohalo.py`. Read [references/api.md](references/api.md) only when exact fields, platform values, or error behavior are needed.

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
5. Submit once. For a remake, keep the request ID and reuse it with the same parameters if the outcome is unknown. Use the returned task ID to check progress.
6. Return the task ID, current status, and full Vidiohalo detail URL. Use `status` for updates. If a job is waiting for credits or a user action, report the action instead of continuing to poll.

## One-click talking video

Require:

- Complete spoken script.
- At least one person image asset ID returned by this site’s asset list or upload.

Ask optionally for the preferred voice, product images, B-roll, speech speed, resolution (`720P` or `2K`), and aspect ratio. Defaults are `720P`, `9:16`, and normal speech speed. For a known stock or ready cloned voice ID from the same site, pass `--voice-id`. A raw `--voice` asset is a timbre reference.

The Agent API derives timing from TTS. If the user wants to use a complete recording or an exact confirmed TTS soundtrack, send them to the same site's Talking Video page to use that workflow. The Agent API accepts a script and voice references and has no fields to attach the confirmed soundtrack or its optional caption calibration script.

Keep the user's spoken wording intact. Natural sentence and clause boundaries help the service plan clips. Let the service choose boundaries within its duration limit. If an original-audio job reports a sync issue, check its existing job page. Eligible clips can be split and recovered automatically. If the page asks for a retry, use the clip-level action there to preserve successful clips.

Example:

```bash
python3 scripts/vidiohalo.py create-oneclick \
  --script "完整口播文案" \
  --person asset_123 \
  --voice asset_456 \
  --resolution 720P \
  --aspect-ratio 9:16
```

## Viral remake

Ask what to replace and whether to keep the original audio or translate Mandarin/English speech. Use authorized MP4 footage with audio, 5 seconds up to the plan limit. Measure the real duration including fractions. Use an uploaded video asset or direct video URL. For a social share link, use the site preview and disclose the separate parsing fee. Never guess a target, region or duration.

- For one person or product use one matching image. Default to planner for detail, normal for a quick preview, or agent for complex shots. Add --language en or another supported code to translate with agent.
- For two people use target person, two --person IDs in order and two different regions. For one person and a product use target both with one image of each type. Both combinations use agent and original audio.
- For translation alone use target voice and --language with no images. Keep the original picture. Custom scripts, voice samples and upscaling are unavailable in remakes.
- If a target is ambiguous, ask for a frame and box or direct the user to the site picker. Region format is seconds,left,top,right,bottom in the original video, coordinates normalized from the top left.

Run a free quote first. Show the source, selected references and their order, tier, language, billable seconds and points to one decimal. CN uses ¥0.10 per point and Global uses US$0.01. Ask for explicit approval before generating. Copy guided.expected_subunits unchanged and use a fresh UUID per approval. Keep that ID for identical retries. If the quote or settings change, ask again. Never fall back to legacy analysis.

```bash
python3 scripts/vidiohalo.py quote-remake --target person --seconds 12.3 --person asset_person
python3 scripts/vidiohalo.py create-remake --target person --seconds 12.3 --person asset_person --source-asset asset_video --expected-subunits "$APPROVED_SUBUNITS" --confirm-points --request-id "$REQUEST_ID"
python3 scripts/vidiohalo.py status "$TASK_ID"
```

Return the task link and status. For requires_action, surface the reason and link. A queued job is still in progress. On failure, check status before any new submission. See the API reference for rates and targeting examples.
