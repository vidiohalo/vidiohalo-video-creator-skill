# Vidiohalo Agent API

Base URLs: CN `https://vidiohalo.com/api`; Global `https://videohalo.ai/api`. Set `VIDIOHALO_API_BASE_URL` to the site owning the key and assets.

All Agent endpoints require a Vidiohalo account and `Authorization: Bearer ${VIDIOHALO_AGENT_KEY}`. Free and paid users can create and revoke this credential in **个人中心 → Agent**. A Key can create billable tasks using that user's point balance. Full plaintext is returned only once and is never stored by Vidiohalo.

## Balance

`GET /agent/v1/balance` returns the account identified by the Agent Key; it accepts no user ID. It is non-billable and creates no task. Available on CN and Global.

- `available_points`: points available to spend now.
- `held_points`: points reserved by unfinished work, excluded from the available balance.
- `monthly_points_remaining`, `topup_points_remaining`: plan allowance and additional-point balances.
- `plan_id`, `subscription_status`, `current_period_end`, `monthly_expires_at`: plan status and expiry information; dates may be null.

All point values are already display units. No user session cookie is needed. Missing, invalid or revoked keys are rejected. A fresh query reflects the same expiry handling as the web wallet.

## Assets

`GET /agent/v1/assets` lists reusable assets. Use ready assets whose MIME type matches the requested role: image for person/product, audio for voice, video for remake source or B-roll.

`POST /agent/v1/assets/upload` accepts multipart form data with binary `file` and `rights_confirmed=true`. Upload first, then pass the returned `id` into a creation request.

## Unified creation endpoint

`POST /agent/v1/creations` uses `workflow` as a discriminator.

### One-click talking video

```json
{
  "workflow": "oneclick",
  "script": "完整口播文案",
  "requirements": "可选的视觉与表达要求",
  "resolution": "720P",
  "aspect_ratio": "9:16",
  "person_asset_ids": ["asset_..."],
  "voice_asset_ids": ["asset_..."],
  "product_asset_ids": [],
  "broll_asset_ids": [],
  "tts_speaker": "zh_male_taocheng_uranus_bigtts",
  "speech_rate": 0
}
```

Both sites support `480P`, `720P` (default) and `1080P` (Pro or Business). Set `aspect_ratio` to `9:16` (default), `16:9` or `1:1`. Built-in presenters work at every resolution. Uploaded presenter images for 1080P need at least 900 pixels on their shorter side. Prefer 1080 or more. Speech rate ranges from `-50` to `100`.

### Viral remake

After approval of the source analysis charge, POST to `/agent/v1/creations` with a fresh `Idempotency-Key`. Use the same key and payload for retries.

```json
{"workflow":"remake","resolution":"720P","aspect_ratio":"source","source_kind":"asset","source_asset_id":"asset_video","requirements":"Keep the presenter. Adapt the script to the new product.","product_asset_ids":["asset_product"],"confirmed":true,"auto_generate":false}
```

Choose the same resolutions as for a talking video. Set the aspect ratio to `source` (default), `21:9`, `16:9`, `4:3`, `1:1`, `3:4` or `9:16`. Preserve the user’s complete brief. Pass portrait IDs in order as `person_asset_ids`. The two image lists can contain up to eight references combined. For a direct video URL use `source_kind=url` and `source_url` instead of `source_asset_id`. Check status at `GET /agent/v1/creations/{id}`. Return the detail link so the user can review the proposal and generation cost before confirming.

### Point accounting

Each point has 100 subunits. These default rates are offline estimates as of 2026-12-17. Use the service quote to confirm the actual reservation and any separate analysis or social link charges.

| Native resolution | CN points per billed second | Global credits per billed second |
| --- | ---: | ---: |
| 480P | 4.11693425 | 6.175 |
| 720P | 8.2338685 | 12.35 |
| 1080P | 16.467737 | 24.7 |

- Talking videos combine the presenter and B-roll in one generation. Round each generated segment up to whole seconds. Lip-sync repairs and cutaways carry no additional charge.
- Remakes can combine visual edits, new performances and reused footage. Each edited shot bills twice its input duration rounded up to a whole second. A 5.01-second edit bills 12 seconds. A new performance bills only its generated seconds. Reused footage and graphics incur no video generation charge.
- Apply the rate to the total billed seconds and round the order up to 0.01 point. A single 10-second 720P segment estimates to 82.34 CN points or 123.50 Global credits.

## Retrying a confirmed request

Send a unique `Idempotency-Key` header (16–128 letters, digits, underscores or hyphens) with the first confirmed request to `POST /agent/v1/creations`. Supply it to the CLI with `--request-id`. Repeat the same header and payload only when recovering that request. To change the voice, content or output, review the new request and create a new ID. A status check uses the returned creation ID.

The CN WorkBuddy marketplace uses a separate OAuth connector. Its temporary operation IDs and attachment tickets do not belong in these API calls.
