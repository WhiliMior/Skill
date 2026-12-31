# SkillFlow：证据驱动的代理协作与迭代

一个小型、可复跑的本地工作流工具包。代理仍然可以自主设计和制作；工作流只把任务卡、交接、真实验收与经验升级的关键边界变成可检查的记录。使用 Python 3.10+ 标准库与 SQLite，不需要模型 API、账号或第三方 Python 库。当前实现是 **可运行的本地协议与验证器**，不是已接入任意平台的自动调度服务。

## 使用方式

- [个人 Dot 工作规范 v4](docs/operator-workflow/v4.md)：用户授权公开的自定义工作流版本，仅供文档参考，不是程序运行入口，不覆盖通用规范或工具权限。
- `skills/route-task/SKILL.md`：在委派复杂任务前定义范围、依赖、产物与验收。
- `skills/system-impact/SKILL.md`：每次新需求先核实全系统影响图、资源生命周期、真实完整旅程与失败回滚；涉及多页交互时读[需求追踪与共享组件](docs/lessons/system-impact-v1.md#需求追踪与共享交互组件适用时)，先定共同接口、动效和返回语义；开发交接前按[真实小闭环与合流门](docs/lessons/system-impact-v1.md#制作阶段的真实小闭环与合流门适用时)证明生产者到真实消费者的贯通，不能代替最终独立验收；`tools/check-system-impact.py` 提供结构完整性检查。
- `skills/verify-delivery/SKILL.md`：让另一执行代理在批准且已核实际入口资格的[独立验收环境](skills/verify-delivery/SKILL.md#独立固定验收环境的资格适用多轮产品迭代)复查冻结候选；长期任务按[持久检查点](docs/lessons/checkpoint-durability-v1.md)保存并回读可恢复的候选。 可见交互按[独立视觉门禁](docs/lessons/visual-acceptance-v1.md)另外检查实际连续画面；混合主题下按同一条目的[局部表面可读性](docs/lessons/visual-acceptance-v1.md#局部表面与全局主题的可读性)检查文字与真实承载背景。
- 互动配乐验收可用[独立听审与场景衔接](docs/lessons/game-music-review-v1.md)，区分作曲判断、离线试验和真实入口录音。
- 持久能力或预览后确认的任务，按[行为验收经验](docs/lessons/behavior-contracts-v1.md)选择[跨版本拒写](docs/lessons/behavior-contracts-v1.md#downgrade-compatibility)及[共享真实可用依据](docs/lessons/behavior-contracts-v1.md#shared-readiness-proof)、[激活身份与待确认目标](docs/lessons/behavior-contracts-v1.md#active-intent-binding)；验证使用实际旧／新档、实际消费端，不替代独立正式验收。
- `skills/left-shift/SKILL.md`：纠错去重、三次阈值、显式记忆和正反例验证。 生成式方法的单例修复按[跨情境复验](docs/lessons/generative-generalization-v1.md)区分通用方法、实例事实与阶段证据，并检查留出和反事实；生成资源按[同一条目的输入合法化与最小探针](docs/lessons/generative-generalization-v1.md#生成资源的生产输入先合法化适用时)只请求未知变量、按实际供应能力构造请求，并分离创作表达与权威事实。 互动叙事可用[匿名人工审读对照](examples/interactive_narrative_review_examples.md)观察选择、因果与真实阶段，不代替实际生成测试。
- `tools/skillflow.py`：实际执行以上记录与门槛的 CLI。
- `examples/`、`experiments/`、`tests/`：纯合成、无私人信息的可复现实验。

route-task、verify-delivery 和 left-shift 共用本仓的 SkillFlow CLI；system-impact 另有独立的规划结构检查器（不替代真实验收）。保留完整 checkout 或显式把可执行文件路径提供给执行者，不要只复制 Markdown 后声称工具已经存在。项目有自己的更严格交付/安全约定时遵循项目约定。

## 快速运行（Unix shell；其他平台可使用等价临时目录）

在本仓根目录：

```sh
python3 -B -m unittest discover -s tests -v
python3 -B experiments/run_pilot.py

work="$(mktemp -d)"
mkdir "$work/candidate"
printf before > "$work/candidate/source.txt"
printf 'required asset' > "$work/candidate/asset.txt"
python3 -B examples/replace_text.py "$work/candidate"

db="$work/ledger.sqlite"
python3 -B tools/skillflow.py --db "$db" init
python3 -B tools/skillflow.py --db "$db" open examples/task.json
python3 -B tools/skillflow.py --db "$db" start replace-demo --actor producer-1
python3 -B tools/skillflow.py --db "$db" ready replace-demo --actor producer-1 --artifact "$work/candidate"
# 实际交付时由未参与制作的另一个代理执行以下命令；此例只是演示角色标签。
python3 -B tools/skillflow.py --db "$db" record-proof replace-demo --verifier verifier-1 --check replace --artifact "$work/candidate"
python3 -B tools/skillflow.py --db "$db" verify replace-demo --artifact "$work/candidate"
```

查看 `--help` 与子命令帮助。失败时 `verify` 返回退出码 2，并输出具体原因；没有证据也算失败。记录某项真实失败时，`record-proof` 返回 2 但保留失败证据。上例使用合成数据，不访问外部网站或项目。

## 任务状态和安全边界

`open → planned → start → producing → ready → record-proof → verify → verified/failed`。若候选内容变化，下一次真实检查会拒绝旧指纹并标为 `stale`，由制作者提交新候选后重新验收。制作者和验收者由角色标识区分，执行器实际独立、身份、授权与环境必须由外围调度核实；字符串不同不是身份认证。SQLite 主键去重任务、每个候选与版本的检查和事件。重开相同任务卡幂等，变更卡片或验证器源码须使用新的任务修订 ID；已经记录的检查证据有内容 SHA，最终验收还会重新执行内置检查而非仅阅读 pass 字段。

卡片要求 `schema_version=1`、唯一 `task_id`、`route`、目标、明确范围（环境、允许修改项）、制作者、检查，可填已有依赖。选择路由不自动授权执行。依赖状态只反映当前账本；交接前应对每个依赖的实际工件重新验收，不把旧状态当成真实工件的证明。

当前受信适配器：

| 适配器 | 真实观察 |
|---|---|
| `exact-text` | UTF-8 文件内容与事先确定的文本是否相同 |
| `required-files` | 指定相对路径的实际文件是否都在候选中 |
| `replacement` | 实际输入/输出是否发生预期替换，且相伴资产是否存在 |

检查定义由调用者选择，不执行任务卡内的任意命令，也不导入候选代码。其它项目真实验收（例如拖动网页组件、游戏交互、画面或真实音频输出）需要由独立代理在实际入口操作，再建设相应受信适配器。不能把此合成案例或文件存在检查代替产品验收。

候选必须为冻结的普通目录，最大 256 MiB；符号链接、非普通文件、路径穿越会拒绝。账本与运行日志放在候选外。指纹覆盖相对路径和文件内容而非权限、时间或空目录；不适合以这些元数据为发布标准的工件。大型工件先按项目规则冻结候选并建设对应适配器。验证器检查前后重新哈希以发现内容变化；不保护针对执行进程主动攻击的并发目录修改。账本放在有访问控制的非共享可信目录；它不是带签名的不可篡改审计系统，管理者改写账本或代码后不可把其作为信任根。保留机器外部的真实独立验收证据。

## 实际协作与事件接入

1. 主统筹负责接收需求、派发、协调资源、汇总与交付；不承担具体制作。选取一名统筹执行者及若干互不冲突的执行者，按独立产物划分，在并发限制中留出独立复验位置。每次新需求先按 [system-impact](skills/system-impact/SKILL.md) 核实上下游与完整资源/用户旅程，再参考→拆解→方案→制作→验收；简单任务可简短说明影响，不为填表扩张任务。
2. 使用项目真实工具启动子任务/CI；卡片及候选指纹是交接契约。改动后的候选须真实重跑，不以完成消息代替通过。独立验收证据应指向实际工件、版本、入口和输出；项目无法实测的部分标受阻。
对于长期组合任务，[持续 checkup 与制作人签收](templates/delivery-checkup.md) 是实际交付边界：在约定间隔持续核对每任务原始需求版本、体验改良证据、当前候选、依赖、阻塞与下一步。独立整体验收通过后由指定制作人判断可收工；最终真实交付收据核对后才标关闭。可用 `python3 -B tools/check-delivery-closeout.py examples/delivery-closeout.json` 演示汇总记录结构校验，不代替实际调度、验证身份、产品验收或发布。

3. `event` 接受与当前任务、候选 SHA 和检查版本绑定的 `candidate.changed`、`ci.completed` 或 `user.correction` 通知 ID，并在 SQLite 去重。它不会调用 CI、自动生成新任务或授权发布。接入真实原生事件时，外围调度核对来源、当前任务和授权，再调用相应子命令及原生派发器。事件到达与实际检测结果必须分开。
4. `verified` 表示当前适配器确认的本地验收，不属于发布状态。实际 Git 移动、合并、外部发布需要调用已授权的仓库工具，并回读版本、构建和运行结果，不能从本地记录直接宣布上线。缺环境/凭据/真实验收能力时报告受阻，禁止声称完成。
5. 小任务不强制套用全部步骤；高代价选型可用两组独立小样，按预定验收标准择优，不为增加参与者而重复工作。

没有配置全局代理运行时、后台监听、CI 密钥或网络账号的自动安装器。要落地到任一平台，接入原生任务 API 和 CI 状态回调，保存实际调度回执，完成事件来源验证和并发/超时管理；这些平台操作不在本地 CLI 里伪造。

## 经验候选、正反例与升级

```sh
python3 -B tools/skillflow.py --db "$db" learn stale-output --event-id issue-1 --summary '输出存在但效果未发生'
python3 -B tools/skillflow.py --db "$db" learn stale-output --event-id issue-2 --summary '同类问题再次发生'
python3 -B tools/skillflow.py --db "$db" learn stale-output --event-id issue-3 --summary '第三次同类问题'
# 显式要求记住时，可首次进入候选。
python3 -B tools/skillflow.py --db "$db" learn explicit-rule --event-id request-1 --summary '用户明确要求记住的规则' --explicit
```

类别由统筹基于具体症状、边界、根因归类；重复事件不会增加计数。候选应优先转换成检查而不是叠加提示文字。`promote --help` 接受两个不同且冻结的回归任务、相同检查定义、正常样本须通过、故障样本须失败；两项都需不同于制作者的当前证据。结果为 `promoted-local`，不是安装、改写全局指令、外发或发布的授权。对真实工作流采纳前核实独立性、误报与回滚点；对公共技能库只发布去身份化规范、合成样本和可公开代码。

## 最小验证实验的含义

`experiments/run_pilot.py` 使用真实的示例 CLI 完成替换，注入缺资产和无效果故障，另检查无关文案任务与留出的打包漏资源/正常包。两轮中分别比较弱文件存在检查和本地证据门槛，输出分母、错放、错拒与重复执行一致性。它是**合成故障注入**，不是浏览器实测，也不是两个模型的 A/B 测试；程序中的角色标签也是模拟。不能将实验正确率外推为实际生产提升，更不声称 100 倍收益。扩大试点时预先冻结目标与标准，从项目真实用户入口对两臂盲评，记录首次通过率、错误宣布通过、返工次数、人工介入、用时与实际代理成本。

## 上游思想与可维护范围

参考 pstack 的真实验收、交接、纠正、反思、盲测和竞争性小样，但不复制其平台专属命令或假定其插件已安装。详见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。本仓是基于这些设计原则独立实现的便携工具。
