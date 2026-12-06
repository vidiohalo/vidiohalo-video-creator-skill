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

Resolution values are `720P` and `2K`. Aspect ratios are `21:9`, `16:9`, `4:3`, `1:1`, `3:4`, and `9:16`. Speech rate ranges from `-50` to `100`.

### Guided viral remake

POST `/agent/v1/remake-quote` with the following JSON. This read-only call checks the selection, reference count and plan. Asset ownership, media and actual duration are checked when processing the submission.

```json
{"guided":{"target":"person","tier":"agent","audio_mode":"original","seconds":20.108,
"person_region":{"time":1.5,"left":0.05,"top":0.1,"right":0.45,"bottom":0.9},
"second_person_region":{"time":1.5,"left":0.55,"top":0.1,"right":0.95,"bottom":0.9}},
"person_asset_ids":["asset_first","asset_second"],"product_asset_ids":[]}
```

Use distinct authorized JPG, PNG or WebP images up to 20 MB each. Map the first and second boxes to their respective images, in order. For single targets, person_region or product_region is optional. Use the original frame time in seconds. Each side must span at least 2% of the picture. Long videos are split and rejoined automatically. Only the matching segment receives frame coordinates.

| Target | References | Tier and sound |
| --- | --- | --- |
| person or product | One matching image | normal, planner or agent with original audio. Translation requires agent |
| person with two boxes | Two person images | agent, original |
| both | One person and one product | agent, original |
| voice | None | source, translate |

Use audio_mode translate with target_language for clear Mandarin or English speech. Supported codes are zh en ja ko de fr pt-BR th id vi ms fil it ru nl pl tr sv es-ES es-MX ar pt-PT fi da no cs hu el ro hi. Dubbing is limited to 360 seconds and the account plan. On-screen text stays unchanged.

After approval POST `/agent/v1/creations` with the same reference arrays, the full returned guided object, workflow remake, confirmed true, requirements set to the target name and source_kind asset plus source_asset_id (or url plus a direct source_url). Send Idempotency-Key with 16–128 letters, digits, underscores or hyphens. Omit legacy output and analysis options. An old client omitting guided may invoke legacy analysis. A successful guided submission goes directly to generation_queued.

GET `/agent/v1/creations/{id}` for status, detail_url, expected_subunits and completed actual_subunits. Resolve relative links against the site origin. Reuse the same key and identical payload on timeout. For changed pricing obtain fresh consent. For insufficient balance open the site to top up. Never resubmit an existing job just to check it.

### Point accounting

CN uses ¥0.10 per point. Global uses US$0.01. Each point has 100 subunits. Quote points and balance fields are already in points. Display one decimal and preserve exact subunits for billing. Remakes reserve the combined picture and translation price on whole source seconds rounded up. No separate analysis charge. Social link parsing on the web is separate.

| Operation | CN approx. points/s | Global approx. points/s |
| --- | ---: | ---: |
| normal ≈480p, up to 16s per segment | 0.9 | 1.3 |
| planner ≈768p, up to 16s | 4.3 | 6.5 |
| agent ≈768p, up to 60s | 8.7 | 13.0 |
| Translation | 0.8 | 1.2 |
| Talking video 720p / 2K, entire narration | 4.3 / 7.6 | 6.5 / 11.4 |
| B-roll 720p / 2K, sum of generated durations | 3.4 / 10.4 | 5.2 / 8.5 |

Talking video and B-roll charges add together even where the pictures overlap. Use the service quote for exact totals and any additional image charges.
