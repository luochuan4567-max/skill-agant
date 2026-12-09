# Blender 白模预演｜本地配置

这套技能负责把文字分镜做成有真实坐标和摄影机轨迹的白模，不用于代替成片模型或特效制作。仓库内容是技能、脚本和测试样例，不包含 Blender 程序。

## 打开和使用

1. 在 Codex 打开本仓库根目录。项目技能入口是 [blender-previs](../.agents/skills/blender-previs/SKILL.md)。如果客户端没有显示技能，直接让代理读取该文件即可。
2. 在执行机器上准备 **Python 3.9+** 和 **Blender 5.2 LTS 或更新**。本地后台模式不需要 API key、MCP、云端账号或显卡渲染服务；渲染是否可用仍取决于运行环境。Windows 可用 PowerShell 的 `py -3`；macOS/Linux 用 `python3`。
3. 在仓库根目录运行：

```powershell
py -3 scripts/blender_previs.py check
py -3 scripts/blender_previs.py smoke --out out/shot-smoke
```

如果自动查找未找到 Blender，PowerShell 中可用环境变量指定真实路径（例子中的目录按实际安装改）：

```powershell
$env:BLENDER_EXE = 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
py -3 scripts/blender_previs.py check
```

## 冒烟测试的验收

- `check`：确认执行电脑上的真实 Blender 版本，不合要求就停止；不安装软件、不改配置。
- `smoke`：在新目录生成一个可编辑 `.blend` 和一份摄影机位置/帧数的 JSON 报告，然后重新打开 `.blend` 验证。可以用 `--stills` 加导首、中、尾三张 PNG。输出格式是 16:9、30 fps、300 帧（10 秒）。这是验证用的占位场景，不是已导出的完整视频。
- 示例请求：「用 Blender 白模预演做法身降临。只保留城、本尊、云层占位和法身。A 固定，B 只提前半秒抬头。先给首、中、尾及轨迹，不换母版与站位。」
- 在工作工程里把城、人物占位、法身、摄影机分集合。四宫格定关键画面，白模定路径、节奏和遮挡，正式母版定外观。用真实摄影机位移来测推拉，焦段另调。输出用新目录；默认不替换正式文件。

## 技能入口

- [blender-core](../skills/blender-core/SKILL.md)：运行、版本和检查。
- [blender-scene-setup](../skills/blender-scene-setup/SKILL.md)：尺度、站位、集合、场景审计。
- [blender-animation](../skills/blender-animation/SKILL.md)：摄像机和关键帧。
- [上游版本及许可证](../UPSTREAM-SKILLS.md)：指定版本的来源、测试与保留范围。
