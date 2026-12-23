# 云工作区的本地启动

工作区引导脚本必须显式提供已经存在且获授权的工作区，目的目录必须严格位于其中。拒绝父级穿越、符号链接、当前 CODEX_HOME、常规用户 .codex 与 .agents/skills 路径，即使 HOME 或 CODEX_HOME 被修改；不访问网络、不覆盖已有不同版本。路径约束只是本地防误操作检查，不证明平台授权或保护对抗性并发文件系统变更；由平台先核对获授权环境。

## 已验收源码归档

先获得独立验收的源归档与单独核对过的 SHA-256：

```sh
mkdir -p "$WORKSPACE/skillflow-runtime"
python3 -B tools/bootstrap-workspace.py \
  --archive "$REVIEWED_ARCHIVE" \
  --sha256 "$EXPECTED_SHA256" \
  --workspace "$WORKSPACE" \
  --dest "$WORKSPACE/skillflow-runtime/$VERSION"
cd "$WORKSPACE/skillflow-runtime/$VERSION"
python3 -B -m unittest discover -s tests -v
python3 -B experiments/run_pilot.py
```

实际任务按需明确读取当前 checkout 的 `skills/route-task/SKILL.md`、`skills/verify-delivery/SKILL.md`、`skills/left-shift/SKILL.md`，使用 `tools/skillflow.py`。运行状态库置于候选之外、获授权的私有工作区中；不得将私人状态库下载到公共仓或对外上传。

## 重连/新云会话恢复

云工作区可能重置。先核对当前环境，检查版本目录和清单；缺失时重放归档安装，不假定之前的运行记录存在。如果已发布并有正式 Git 访问，则使用经独立核对的精确公开提交：

```sh
git clone "$PUBLIC_REPOSITORY_URL" "$WORKSPACE/skillflow-runtime/reviewed"
git -C "$WORKSPACE/skillflow-runtime/reviewed" checkout --detach "$VERIFIED_COMMIT_SHA"
git -C "$WORKSPACE/skillflow-runtime/reviewed" rev-parse HEAD
git -C "$WORKSPACE/skillflow-runtime/reviewed" status --porcelain
```

检查提交与批准值一致、工作区干净，再执行 README 测试和真实入口。Git 网络或账号权限受限时使用已授权发布文件、正式连接器或验收归档，不绕过限制。归档安装或远端 Git 取回只是恢复源码，并不能恢复丢失的本地账本；相关候选须重新验收，旧状态不作为事实。

## 技能发现边界

工作区 Markdown 与共用 CLI 可以通过明确路径调用。平台认可的 Skill 安装器在有权限时可从 GitHub 安装标准 Skill，但本仓三个 Skill 共用项目根部 CLI，不宜单独复制 Markdown。工作区 bootstrap 不等同于全局注册，不能声称自动加载已经开启。全局目录不可写或未获明确修改授权时，使用工作区路径和明确读取，绝不改变受保护配置；原生调度、CI、发布需要另通过正式工具。
