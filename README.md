# Hermes Harness Skills

为 [Hermes Agent](https://hermes-agent.nousresearch.com) 精心打磨的自定义技能集 - 覆盖社交媒体运营、金融分析、Web 自动化等领域。

## 技能清单

### 📱 社交媒体

| 技能 | 说明 |
|------|------|
| **wechat-mp-publisher** | 微信公众号文章发布全流程：选题 → 改写 → 排版 → 配图 → 发布 |
| **xiaohongshu-publishing** | 小红书笔记撰写与发布：爆款文风、AI 配图、分段排版 |
| **weibo-user-analysis** | 微博用户数据分析：通过移动端 API 无登录获取用户内容与画像 |
| **hot-trend-monitor** | 多平台热点监控：微博/知乎/B站/头条热搜聚合 + AI 趋势分析 |
| **hermes-tweet** | Hermes Agent X/Twitter 插件：搜索推文、读取回复、发布推文、发送 DM、监控趋势，并用 Xquik 对写操作做审批门控 |

### 💰 金融

| 技能 | 说明 |
|------|------|
| **stock-analysis** | A股/港股/美股智能分析：实时行情、AI 决策仪表盘、自选股监控 |
| **tianyingju-trading-assistant** | 天赢居炒股体系：五步流程法 + 13 体系共振评分 + 仓位纪律 |

### 🔧 工具 & 自动化

| 技能 | 说明 |
|------|------|
| **chrome-devtools-web-automation** | Chrome DevTools 自动化：登录、表单填写、数据抓取 |
| **model-capability-fallbacks** | 模型能力降级方案：图片分析替代、跨模型咨询 |
| **fix-cfg-get-import-error** | 修复 `ImportError: cannot import name 'cfg'` 常见问题 |

## 安装

```bash
# 克隆仓库
git clone https://github.com/CarolineWinter88/openclaw-hermes-skills.git

# 链接到 Hermes skills 目录
mkdir -p ~/.hermes/skills
ln -s "$(pwd)/openclaw-hermes-skills/skills/"* ~/.hermes/skills/
```

或将单个 skill 复制到 `~/.hermes/skills/<category>/<skill-name>/`。

## 目录结构

每个技能包含：
```
skill-name/
├── SKILL.md          # 核心指令与工作流
├── references/       # 参考文档（API、数据结构等）
├── scripts/          # 辅助脚本
└── assets/           # 模板与静态资源
```

## 贡献

这些技能在 Hermes Agent 实际工作流中打磨而成，欢迎提 Issue 和 PR。

## License

MIT
