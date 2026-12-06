# Vidiohalo 智能体技能

把 Vidiohalo 自己开发的智能体技能安装到 WorkBuddy、龙虾（OpenClaw）、Codex 等支持 SKILL.md 的智能体中，结合本地资料、知识库和 AI 工作流创建视频。请先确认所用软件支持安装技能并运行 Python 脚本。

这个仓库是一个可直接安装的 Agent Skill。它会通过 Vidiohalo Agent API：

- 查询和复用你的 Vidiohalo 素材；
- 上传已获授权的图片、音频和视频；
- 创建一键口播视频；
- 使用带音轨的视频直链或视频资产，先报价再确认复刻；
- 查询生成进度，并返回 Vidiohalo 任务详情页。

Skill 创建的任务会像网页端任务一样显示在 Vidiohalo 的“任务”页面中，并使用同一个账户的点数和套餐权限。

## 前提条件

- Python 3.10 或更高版本；
- 支持 `SKILL.md` 的 Agent；
- Vidiohalo 账户（Free 和付费套餐均可使用）；
- 一个 Vidiohalo Agent Key。

## 安装

### 方式一：让 Codex 安装

把这个仓库地址发给 Codex，并说：

```text
请安装这个 Skill：https://github.com/vidiohalo/vidiohalo-video-creator-skill
```

### 方式二：手动安装

```bash
mkdir -p ~/.codex/skills
git clone https://github.com/vidiohalo/vidiohalo-video-creator-skill.git \
  ~/.codex/skills/vidiohalo-video-creator
```

安装后重新启动 Codex，或打开一个新任务，让它重新发现 Skill。

如果你的 Agent 使用其他 Skill 目录，把仓库克隆到该 Agent 的 Skill 目录即可。仓库根目录本身就是完整的 Skill。

## 配置 Agent Key

1. 登录 [Vidiohalo](https://vidiohalo.com)。
2. 打开 **个人中心 → Agent**。
3. 创建 Agent Key。完整 Key 只会显示一次，请立即保存到安全的密码管理器。
4. 在运行 Agent 的环境中配置：

```bash
export VIDIOHALO_AGENT_KEY='你的 Agent Key'
```

请勿把 Agent Key 粘贴到聊天、截图、代码、命令行参数或 Git 仓库中。这个 Key 代表你的账户权限，发起视频生成会消耗账户点数。

默认连接 `https://vidiohalo.com/api`。Global 账户请配置 `VIDIOHALO_API_BASE_URL=https://videohalo.ai/api`，素材和 Key 必须属于同一站点。连接本地环境时可配置：

```bash
export VIDIOHALO_API_BASE_URL='http://localhost:8000'
```

## 复刻与计费

例如“把视频左边和右边的人分别换成这两张照片里的人，保留原声。先告诉我要多少点。”在原片上分别确认两个选框和参考图顺序。智能档支持双人替换，也支持同时换一人和一件商品。单个对象可用快速、精细或智能档。只翻译配音可保留原画面，翻译同时替换一个对象需用智能档。原片需带音轨，至少 5 秒。三档都自动分段。社交分享链接请在网站预览，解析成功另计费。

CN 每点 ¥0.10，Global 每点 US$0.01。口播按完整配音时长和额外生成的空镜时长分别计费。复刻按原片秒数向上取整，翻译配音另计，不另收分析费。展示点数四舍五入到一位小数，提交使用接口原样返回的整数 expected_subunits。详见[费率与接口](references/api.md)。

## 命令行示例

```bash
python3 scripts/vidiohalo.py balance
python3 scripts/vidiohalo.py list-assets
python3 scripts/vidiohalo.py quote-remake --target product --seconds 8.3 --product asset_product
```

核对报价后，取得用户对素材与扣费的明确确认。将返回的 guided.expected_subunits 填入 APPROVED_SUBUNITS，每次新确认生成一个 REQUEST_ID。超时重试必须沿用同一编号和参数。

```bash
python3 scripts/vidiohalo.py create-remake --target product --seconds 8.3 --product asset_product --source-asset asset_video --expected-subunits "$APPROVED_SUBUNITS" --confirm-points --request-id "$REQUEST_ID"
python3 scripts/vidiohalo.py status "$TASK_ID"
```

2.0 版用结构化目标和选框替代旧版自由描述。旧版调用仍可查询已有任务。新任务在确认后直接生成。更多示例见 [SKILL.md](SKILL.md)。

一键口播支持脚本、参考素材、已有音色 ID 和语速。要使用完整朗读原声或确认过的配音，请进入网页一键口播流程。成片页面可下载视频、生成封面和发布文案、调整字幕并下载 SRT，以及重做支持调整的片段。

手机端从右上角菜单进入任务和个人中心。任务遇到缺资料或点数不足时，继续处理原任务。

## 权限与安全

- 只上传你拥有或已获授权使用的素材；
- 不要用 Skill 处理未经授权的私人、版权或身份敏感内容；
- Agent Key 仅通过环境变量读取，客户端不会把它写入文件；
- 完整 Key 不会出现在正常输出中；
- 如怀疑泄露，请立即在 Vidiohalo **个人中心 → Agent** 停用旧 Key 并创建新 Key。

更多字段和错误码见 [Agent API 参考](references/api.md)。

## 仓库结构

```text
.
├── SKILL.md
├── agents/openai.yaml
├── references/api.md
└── scripts/vidiohalo.py
```

## 开发与验证

```bash
python3 -m py_compile scripts/vidiohalo.py
python3 scripts/vidiohalo.py --help
```

如果本机安装了 Codex 的 `skill-creator` 校验工具，也可以运行其 `quick_validate.py` 验证目录结构和 frontmatter。

## License

[MIT](LICENSE)


## 查询剩余点数

可以直接对智能体说“查一下我还剩多少点”。技能会使用当前站点的 Agent Key 查询余额，不创建任务、不扣点。

```bash
python3 scripts/vidiohalo.py balance
```

返回可用点数、任务冻结点数、套餐与补充点数余额以及到期时间。冻结点数不计入可用余额；不同站点的余额分别查询。
