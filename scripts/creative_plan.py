"""Offline bilingual promo briefs. Each case describes a tutorial about a workflow."""
import argparse
import json
from uuid import uuid4

# Common editorial questions, never promises about footage that has not been made.
CASES = {
    "vh01": (
        ("便携咖啡机", "同一款{}，客户要三条，第二条拍什么？", "第一条拍早高峰。现在把场景换到酒店房间，再换到营地。每次先写顾客遇到的麻烦，再让商品出场。", "把三个开场并排读，留下最像顾客会说的那句。", "三张不同场景的开场卡"),
        ("portable coffee maker", "Three videos for the same {}. What goes in the second one?", "Start with the morning rush. Now try a hotel room, then a campsite. Name the problem before showing the product.", "Read the openings side by side and keep the one your customer would say.", "Three opening cards in different settings"),
    ),
    "vh02": (
        ("随行杯", "顾客问{}好不好洗，怎么拍才说得清？", "把问题写在画面上。拍下最难清洁的位置，再用真实操作回答。清洗方式先和说明书核对。", "回放这段特写，看看它能不能单独回答问题。", "产品说明与清洁实拍"),
        ("travel mug", "Is this {} easy to clean? How would you show it?", "Put the question on screen. Film the hardest spot to reach. Check the care guide before demonstrating the actual steps.", "Replay the close-up. Can it answer the question on its own?", "Care instructions and real cleaning demo"),
    ),
    "vh03": (
        ("收纳包", "{}的片子只错了一镜，值得从头再做吗？", "先保存原版，标出出错的那一秒。看清片段重做的报价，再决定要不要改。", "最后把两版停在同一帧，对照改动、时间和实际费用。", "原片、重做片段及脱敏费用记录"),
        ("organizer", "One shot of the {} is wrong. Start over?", "Save the original and mark the exact second. Check the cost to redo just that clip before committing.", "Pause both versions on the same frame. Compare the change, time and actual cost.", "Original, revision and redacted cost record"),
    ),
    "vh04": (
        ("台灯", "背景有点乱，{}的结构也不对，先修哪里？", "把产品原图放在旁边，从连接位置开始比对。影响使用判断的地方，宁可补一段实拍。", "现在再看这两个镜头，你会把预算留给哪一个？", "实物结构图和两处问题的特写"),
        ("reading lamp", "Messy background or the wrong shape on a {}. Which do you fix?", "Compare the connection points with a real photo. Film the actual product if the detail changes how someone would use it.", "Watch both clips again. Which one gets your budget?", "Product reference and two detail shots"),
    ),
    "vh05": (
        ("背包", "换了出镜人，手里的{}还能看吗？", "用有权使用的原片和人物素材。把新旧两版同时暂停，分别看拿起、遮挡和放下的瞬间。", "逐帧核对手指和商品轮廓，再决定能不能交片。", "授权对照画面和三个停帧"),
        ("backpack", "The presenter changed. Did the {} change too?", "Use footage and a portrait you have permission to use. Pause both versions at the lift, the overlap and the release.", "Check the fingers and product outline before you approve the cut.", "Cleared comparison shots and three freeze frames"),
    ),
    "vh06": (
        ("咖啡壶", "把{}的中文介绍换成英语，先检查哪一句？", "先找品名和单位。把直译读一遍，再听实际配音，记录它能不能跟上画面。", "保留原句和实测时长，标出还需要人工改写的位置。", "获授权旧片、双语文本和配音时长"),
        ("coffee pot", "Localizing a {} demo. Which line needs checking first?", "Start with the product name and units. Read the literal translation, then listen to the dub and time it against the footage.", "Keep both timings and flag the line that needs a human rewrite.", "Authorized footage, bilingual text and timing"),
    ),
}
PLATFORMS = {
    "douyin": ("dy", 3, "第一帧先给矛盾", "Lead with the problem"),
    "xiaohongshu": ("xhs", 5, "封面保留问题，结尾留检查清单", "Question cover and a checklist ending"),
    "channels": ("wx", 4, "用顾客提问开场，配大字字幕", "Open with a customer question and readable captions"),
    "kuaishou": ("ks", 3, "先看真实操作，再讲方法", "Open with a hands-on demonstration"),
    "youtube": ("yt", 3, "首帧展示目标结果，末尾对照", "Show the target first and compare at the end"),
    "tiktok": ("tt", 2, "问题叠字，立即切换对照画面", "Overlay the question and cut directly to the comparison"),
}


def plan(case, language, platform, sequence, subject=None):
    en = language == "en"
    default, hook, body, end, evidence = CASES[case][int(en)]
    short, first_cut, zh_direction, en_direction = PLATFORMS[platform]
    direction = en_direction if en else zh_direction
    subject = (subject or default).strip()
    if not subject or len(subject) > 64 or not 1 <= sequence <= 99999:
        raise ValueError("Invalid subject or sequence")
    hook = hook.format(subject)
    if platform == "xiaohongshu":
        hook = ("Save this checklist. " if en else "这份清单先收好。") + hook
    elif platform == "channels":
        hook = ("Someone asked me this. " if en else "有人问我，") + hook
    elif platform in ("tiktok", "kuaishou"):
        hook = ("Watch closely. " if en else "看仔细了。") + hook
    campaign = f"{case}-{short}-{sequence:03d}"
    # Site selection for real production is independent of the script language.
    link = f"/examples/{case}?utm_source={platform}&utm_medium=video&utm_campaign={campaign}"
    inputs = ["Authorized presenter" if en else "已获授权的出镜人", evidence]
    return {
        "case": case, "language": language, "platform": platform, "campaign": campaign, "link": link,
        "request_id": uuid4().hex, "assets": inputs,
        "shots": [
            {"from_s": 0, "to_s": first_cut, "visual": direction, "line": hook},
            {"from_s": first_cut, "to_s": 19, "visual": evidence, "line": body},
            {"from_s": 19, "to_s": 27, "visual": "Side-by-side check" if en else "并排核对结果", "line": end},
        ],
        "review": ("Suggested timing only. Verify every claim and add your own evidence before publishing."
                   if en else "秒数为分镜预算。上线前核对事实、授权和真实对照素材。"),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("case", choices=CASES)
    p.add_argument("--language", choices=("zh", "en"), required=True)
    p.add_argument("--platform", choices=PLATFORMS, required=True)
    p.add_argument("--sequence", type=int, required=True, help="Unique number for this case and platform")
    p.add_argument("--subject")
    print(json.dumps(plan(**vars(p.parse_args())), ensure_ascii=False, indent=2))
