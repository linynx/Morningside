# Morningside

在纽约上城的晨边高地散步。从 Low Steps 出发，步行穿过校园，沿街走到停靠的敞篷车旁，再切到驾驶座看街区。

这是一个独立的校园漫游原型。当前主线是 macOS 上的 Unreal Engine 5.8 项目，角色、步行、碰撞和驾驶共用同一套场景。建筑外观和标高参考了公开资料，未经核实的楼层和室内空间仍有缺口。它只用于游戏体验。

## 这个仓库包含什么

| 目录 | 用途 |
| --- | --- |
| [Campus](output/hero44/Campus) | UE 游戏模块、输入、镜头、环境、行人和车辆 |
| [Studio](output/hero44/Studio) | MetaHuman 编辑工程描述。角色生成与材质脚本位于上一级 |
| [src](src) | 校园几何、地形、测绘处理、Blender 和 UE 导出工具 |
| [ground44-crowd](output/ground44-crowd) | 用场景三角面独立复算行人所在地面的高度 |
| [manifest.json](output/hero44/manifest.json) | 本地数据分组、文件数、字节数和 SHA-256 摘要 |

这是源码仓库。直接克隆可以检查代码，但运行游戏还需要本地场景数据、贴图、声音、动作和获授权的角色资源。清单只能验证已有文件，无法恢复文件内容。网站有独立的版本记录。旧版导出脚本中的数据路径对应制作环境，完整校园无法仅从这个仓库重新生成。

## 检查源码

使用 Python 3.12 或更新版本、uv 和 Node.js 22.15 或更新版本。下面的检查只读取 Git 跟踪的文件，检查脚本语法、项目描述和清单格式。

```sh
uv run --no-project --python 3.13 python -B check_source.py
```

## 在已有资源的 Mac 上运行

1. 安装 UE 5.8、MetaHuman Creator Core Data 和匹配的 Xcode 工具链。引擎默认位于 `$HOME/Epic Games/UE_5.8`，也可用 `UE_ROOT` 指定。
2. 按清单中的相对路径恢复本地数据。在根目录运行下面两条命令。首次启动会编译 C++ 模块。

```sh
uv run --frozen python -B output/hero44/assets.py --check
"./Play Hero.command"
```

用 WASD 移动，按住 Shift 跑步。Tab 切换人物近景，V 切换视角，M 打开地图。按 P 到车辆旁，T 上下车，驾驶时用空格刹车。

## 角色与回归测试

- 现有主角是虚构的青年林屿。用 `assets.py --check --studio` 同时核对可编辑的角色源工程。正常游玩和测试无需重新提交角色。
- 要制作新角色，在空白 Studio 副本中用 UE Python 先执行 `study.py`，再执行 `create.py`。后者需要 Epic 登录，并会向 Epic 提交角色以生成绑定和贴图。只有显式设置 `MORNINGSIDE_EPIC_RIG=1` 时才允许执行。已有角色会阻止重复创建。
- 在该工程中执行 `mask.py` 生成服装遮罩，再同步 `Content/MetaHumans` 和 `Content/Movement` 内新增的材质到 Campus，保留原有动作数据。确认改动后运行 `assets.py --write` 更新资源摘要。
- `bash output/hero44/smoke.command` 会依次运行近景、步行和驾驶，更新本地测试截图、日志及校验记录。脚本会检查眨眼、头身同步、上下车状态、碰撞恢复和行人地面高度。仍需人工查看衣物穿插、接触动作和画面观感。

## 数据来源

几何工具参考了 OpenStreetMap 贡献者的地图数据（ODbL）、纽约市公开建筑模型、激光雷达测量和校方公开资料。各工具保留相应来源说明。Unreal Engine、MetaHuman、第三方模型与素材按各自许可使用。请在本地保留原始授权和署名。
