# Vidiohalo 智能体技能

把 Vidiohalo 自己开发的智能体技能安装到 WorkBuddy、龙虾（OpenClaw）、Codex 等支持 SKILL.md 的智能体中，结合本地资料、知识库和 AI 工作流创建视频。请先确认所用软件支持安装技能并运行 Python 脚本。

这个仓库是一个可直接安装的 Agent Skill。它会通过 Vidiohalo Agent API：

- 查询和复用你的 Vidiohalo 素材；
- 上传已获授权的图片、音频和视频；
- 创建一键口播视频；
- 通过视频直链或视频资产发起复刻分析，查看方案和费用后再确认生成。
- 查询生成进度，并返回 Vidiohalo 任务详情页。

Skill 创建的任务会像网页端任务一样显示在 Vidiohalo 的“任务”页面中，并使用同一个账户的点数和套餐权限。

## 在 WorkBuddy 中使用

在中国站使用 WorkBuddy 市场版时，直接连接「视频光环」并登录授权。微信小程序若提示无法授权，请用同一 WorkBuddy 账号在独立 App 或电脑端完成连接，再回到小程序查一次点数。无需在聊天里发送密码、验证码或密钥。收到受理编号请按提示查进度，等音色就绪后再做口播。

从本仓库安装的是独立 Agent Skill，使用下方的 Agent Key。两种授权相互独立。口播和复刻均支持 480P、720P 和 1080P，默认 720P。1080P 需要 Pro 或 Business 套餐。新版口播已包含空镜和口型修复。复刻先确认分析费用，等分析完成后在项目页核实方案和生成报价。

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

确认用户有权使用原片和参考图，写明要保留和修改的内容。若要换商品，请补充新商品事实以及需要重写的对白。换语言、指定对象和时长限制也可写进需求。

分析参考片会消耗点数。社交链接请在网站预览，解析成功另计费。取得用户对素材和分析费用的明确确认后再提交。每次新确认使用独立的 REQUEST_ID，超时重试沿用原编号和原参数。到任务详情页核对方案和生成报价后再确认生成。

## 命令行示例

```bash
python3 scripts/vidiohalo.py balance
python3 scripts/vidiohalo.py list-assets
python3 scripts/vidiohalo.py create-remake --requirements "保留演员和开场，按新商品信息重写台词。" --product asset_product --source-asset asset_video --confirm-points --request-id "$REQUEST_ID"
python3 scripts/vidiohalo.py status "$TASK_ID"
```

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

## 生成规格与点数

国内站与国际站的口播均为 9:16。口播与复刻支持原生 480P、720P 和 1080P，命令行默认 720P。1080P 需 Pro 或 Business 套餐，内置人物可用，自备人物图短边至少 900 像素，建议 1080 像素以上。

口播的主播与空镜合并计费，口型修复不加价。复刻逐段判断，局部编辑按输入时长向上取整，输入与输出各计一次，重新表演只计生成时长。参考片分析、分享链接解析单独计费。可查看[分站费率与计算示例](references/api.md#point-accounting)，实际以服务报价为准。

## 重试和本地检查

每次确认后先生成一个新的 UUID，口播和复刻均使用 `--request-id` 传入。同一提交超时后沿用相同编号和参数，改稿或换素材请先重新确认。遇到需要补充点数、授权或核对方案的提示时暂停提交。

在公开仓库根目录可运行 `python3 -B -m unittest discover -s tests`。测试使用模拟接口，不需要账户，也不消耗点数。
