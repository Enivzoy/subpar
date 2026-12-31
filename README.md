## SubPar 0.4.0 for Claude

Download the [Claude plugin](packages/subpar-v0.4.0.plugin) or run `claude --plugin-dir ./plugin` from this branch. The [plugin guide](plugin/README.md) covers focused lookups, updated MythicCraft references and the optional [Kotlin connector](plugin/skills/subpar/integration/paper/README.md) for CardinalBridge and Neuron. See [builds and measurements](DEVELOPMENT.md) for independent verification.

The original reference manual follows below.

<div align="center">

# SubPar · MythicCraft 游戏玩法工程手册

**给 AI agent 与人类工程师的 Minecraft 玩法系统工程实现指南**

[![Minecraft](https://img.shields.io/badge/Minecraft-[26.3+]-green.svg)]()
[![Paper](https://img.shields.io/badge/Paper-[build]-brightgreen.svg)]()
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)
[![Docs](https://img.shields.io/badge/docs-80%20sections-informational.svg)](SKILL.md)

[快速开始](#-快速开始) · [设计哲学](#-设计哲学) · [插件分层](#-架构与插件分层) · [贡献指南](#-贡献指南) · [FAQ](#-常见问题)

</div>

---

## 📖 这是什么

`SKILL.md` 是一份面向 **AI agent 与开发者**的 Minecraft 玩法系统工程实现手册。它的目标不是提供零散的代码片段，而是产出**可交付、可玩的“垂直切片”系统**。

在本手册的语境下，一个「功能」必须是一个**垂直切片**，同时包含以下七个部分：

| # | 组成 | 说明 |
|---|------|------|
| 1 | 触发 Trigger | 玩家/世界如何启动这个系统 |
| 2 | 校验 Validation | 前置条件、权限、资源、目标合法性 |
| 3 | 状态 State | 权威状态存放位置与作用域 |
| 4 | 表现 Presentation | 视觉、音效、提示、UI |
| 5 | 失败路径 Failure Path | 失败时会发生什么（必须明确） |
| 6 | 清理 Cleanup | 幂等的回收路径 |
| 7 | 测试 Test | 可复现的验证方式 |

> 少任何一项，都不算「完成」。

### 它是什么 / 它不是什么

| ✅ 是 | ❌ 不是 |
|------|--------|
| 可落地为插件配置与代码的工程规范 | 插件 API 文档的替代品 |
| 强调版本纪律与运行时验证的实践手册 | 一份「复制粘贴即可用」的配置合集 |
| 面向复杂系统的架构建议 | 针对单个小游戏的快速教程 |
| 可被 agent 按章节引用的指令源 | 与具体服务器版本无关的通用理论 |

---

## 🎯 设计哲学

本手册的所有规则都服务于一个目标：**让系统在真实服务器上活着，而不是在文档里活着。**

### 1. 已安装的插件 jar 才是运行时契约

文档可能比软件新。任何机制都必须对照**实际服务器构建**验证，而不是对照 wiki 验证。

- 先读版本，再读文档。
- 先跑最小复现，再写完整实现。
- 把「文档说有」与「服务器确实有」视为两件事。

### 2. 禁止用全局变量承载队伍 / 玩家进度

全局变量是多人与重载场景下的头号事故来源。状态必须显式限定作用域：

| 作用域 | 用途 |
|--------|------|
| `SKILL` | 单次技能执行内的临时状态 |
| `CASTER` / `TARGET` | 与具体实体绑定的状态 |
| `WORLD` | 与世界/实例绑定的状态 |
| `GLOBAL` | **仅当确实需要全服共享时**才允许使用 |

> 队伍进度、玩家进度、谜题进度 —— 一律不得进入 `GLOBAL`。

### 3. 每个效果、任务、修饰符都必须有幂等清理路径

清理必须在**所有**退出路径上执行，且重复执行不产生副作用：

- 成功结束
- 失败 / 中断
- 超时
- 玩家退出
- 插件重载
- 服务器关闭 / 插件禁用

### 4. 失败即关闭（Fail Closed）

当目标或实例无法解析时：

- **不要猜测**
- **不要回退到「全局玩家」或「最近的玩家」**
- 记录诊断信息，然后**什么都不做**

静默失败优于错误的成功。

### 5. 拒绝反模式

以下写法在评审中**直接打回**：

- ❌ 100 行以上的单体技能定义
- ❌ 用 placeholder 做权限判定
- ❌ 永久属性修饰符，没有任何移除逻辑
- ❌ 每 tick 扫描全服玩家
- ❌ 用「看起来能用」代替「已验证能用」
- ❌ 没有失败路径的机制

---

## 🏗 架构与插件分层

手册基于一套固定的插件栈，并为每一层分配**明确的职责边界**，以避免功能重叠导致的冲突。

| 层 | 插件 | 拥有的职责 | 不得越界 |
|----|------|-----------|---------|
| 实体 / 技能 | **MythicMobs** | 实体定义、技能执行、目标选择 | 不得承担权威持久状态 |
| 物品 / 世界资产 | **MythicCrucible** | 物品、装备、词缀、自定义方块、世界生成资产 | 不得承担实例生命周期 |
| 实例 / 副本 | **MythicDungeons** | 实例、房间、门、函数、运行生命周期 | 不得承担战斗数值判定 |
| NPC | **Citizens** | 持久 NPC 身份、导航 | 不得承担玩法状态 |
| 显示 | **PlaceholderAPI** | 显示字符串 | **绝不可用于授权判定** |
| 权威逻辑 | **Paper / 自定义插件** | 权威谜题状态、持久进度、多人协调、安全 | 不得绕过上述层的既有能力重复造轮子 |

### 一句话原则

> **展示层只负责展示，权威层只负责裁决。**

---

## 📂 仓库结构

> 以下为示意结构，请按实际仓库调整。

```text
.
├── SKILL.md                  # 主手册（80 节，10 部分 + 附录）
├── README.md
├── CONTRIBUTING.md
├── CODE_OF_CONDUCT.md
├── CHANGELOG.md
├── docs/
│   ├── sections/             # 按章节拆分的可引用片段
│   ├── evidence/             # 证据等级标注与验证记录
│   └── changelog/            # 插件版本变更追踪
├── examples/                 # 可运行的最小垂直切片示例
│   ├── damage-pipeline/
│   ├── dungeon-instance/
│   └── ability-economy/
├── tests/                    # 测试用例与验证脚本
├── .github/
│   ├── workflows/            # CI
│   ├── ISSUE_TEMPLATE/
│   └── PULL_REQUEST_TEMPLATE.md
└── tools/                    # 校验脚本、配置 linter
```

---

## 🚀 快速开始

### 1. 前置检查（Pre-flight Report）

**在写任何配置或代码之前**，必须先产出一份 Pre-flight Report，明确以下版本信息：

```yaml
preflight:
  minecraft: "[例如 1.21.4]"
  java: "[例如 21]"
  paper: "[build 号]"
  mythicmobs: "[版本]"
  mythiccrucible: "[版本]"
  mythicdungeons: "[版本]"
  citizens: "[版本]"
  placeholderapi: "[版本]"
  custom_plugin: "[版本 / commit]"
```

> ⚠️ 版本不明确时，手册中的所有「文档化」结论都应视为**待验证**。

### 2. 安装顺序

建议按依赖关系安装：`Paper → MythicMobs → MythicCrucible → MythicDungeons → Citizens → PlaceholderAPI → 自定义插件`。

### 3. 验证最小切片

不要一上来就实现完整系统。先实现一个最小垂直切片，跑通「触发 → 校验 → 状态 → 表现 → 失败 → 清理 → 测试」全链路，再逐步扩展。

### 4. 按章节引用

实现时以章节号精确引用手册，例如：

```text
实现 §68.3 的伤害管线接入，并遵循 §12 的作用域规则。
```

---

## 🏷 证据等级

手册中每一条结论都带有证据等级标注，用于表达其**可信度**：

| 标签 | 含义 | 使用建议 |
|------|------|---------|
| **Documented** | 官方文档明确记载 | 仍需在服务器上做一次冒烟验证 |
| **Verified pattern** | 已在真实服务器上验证可行的写法 | 可直接采用 |
| **Architecture recommendation** | 架构层面的建议，非插件强制 | 结合项目规模判断 |
| **Verify on server** | 未经验证、需自行确认 | **上线前必须验证** |

> 贡献内容时，请为你的每条新增结论标注证据等级。没有标注的结论会被要求补充。

---

## 🧪 测试与 CI

- 每个垂直切片**必须**附带至少一个可复现的测试或验证步骤。
- CI 至少覆盖：
  - YAML / 配置语法校验
  - 章节引用完整性检查（`§x.y` 是否存在）
  - 证据等级标注检查
  - 清理路径静态检查（是否存在无移除的属性修饰符）
- 涉及运行时行为的验证，请在 PR 中附上 `tests/` 下的复现步骤与日志。

```bash
# 本地校验（示例）
make lint        # 配置与格式检查
make test        # 运行验证用例
make check-refs  # 章节引用检查
```

---

## 🤝 贡献指南

我们欢迎一切形式的贡献：新增章节、修正错误、补充验证记录、翻译、示例系统。

### 提交 Issue

请使用对应的 Issue 模板，并包含：

- **环境信息**：完整的 Pre-flight Report
- **复现步骤**：最小可复现路径
- **期望行为 vs 实际行为**
- **日志 / 截图**
- **涉及章节号**（如适用）

### 提交 PR

PR 检查清单：

- [ ] 变更内容与某个章节或垂直切片相关
- [ ] 新增结论已标注**证据等级**
- [ ] 涉及运行时行为的改动附有验证步骤或日志
- [ ] 无新增反模式（见[设计哲学](#-设计哲学)第 5 条）
- [ ] 所有新增效果 / 修饰符都有幂等清理路径
- [ ] 章节引用（`§x.y`）有效
- [ ] 已更新 `CHANGELOG.md`
- [ ] 文档变更保持中英文术语一致（首次出现处标注英文原名）

### 提交信息规范

采用 Conventional Commits：

```text
feat(section): 新增 §42.7 程序化生成层级瓦片
fix(damage): 修正 §68.3 中流血效果的清理遗漏
docs(evidence): 将 §31.2 的证据等级更新为 Verified pattern
chore(ci): 增加章节引用检查
```

### 翻译贡献

翻译需遵循：

- 技术术语首次出现时保留英文原名，如「垂直切片（vertical slice）」
- 配置项、命令、变量名**不翻译**
- 证据等级标签保持英文原文，避免歧义
- 译文与原文结构一一对应，便于对照

### 代码风格

- 配置优先使用显式命名，避免隐式默认值
- 技能定义保持单一职责，超出复杂度阈值应拆分
- 所有临时状态必须有明确的销毁点

---

## ❓ 常见问题

**Q：为什么不能直接用全局变量？单机测试明明是好的。**
A：单机能跑不等于多人和重载场景能跑。全局变量在队伍隔离、实例切换、插件重载时会互相污染，且问题往往在线上才暴露。

**Q：PlaceholderAPI 为什么不能做权限判定？**
A：placeholder 是**显示层**，可被伪造、可被覆盖、求值时机不确定。授权必须由权威层裁决。

**Q：文档里写了这个功能，为什么还要验证？**
A：文档可能对应更新的版本。运行时契约以**已安装的 jar** 为准。

**Q：一定要按七个部分做垂直切片吗？小功能也要？**
A：小功能可以简化，但**失败路径**与**清理路径**不能省。这两项是线上事故的主要来源。

**Q：我可以只用其中一部分插件吗？**
A：可以。分层是职责划分，不是强制依赖。但请遵守「展示层只负责展示，权威层只负责裁决」的边界。

---

## 🗺 路线图

- [ ] 补齐全部 80 节的证据等级标注
- [ ] 为每个示例系统补充端到端验证脚本
- [ ] 增加版本兼容矩阵自动生成
- [ ] 提供英文版与中文版对照阅读
- [ ] 增加 agent 引用格式的机器可读索引

---

## 📄 许可

本项目采用 [LICENSE] 许可证，详见 [LICENSE](LICENSE)。

## 🙏 致谢

感谢 [列出贡献者 / 上游项目 / 参考实现]。

---

<div align="center">

**展示层只负责展示，权威层只负责裁决。**

[回到顶部](#subpar--mythiccraft-游戏玩法工程手册)

</div>
