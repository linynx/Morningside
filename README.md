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

## 从 114 街上车

[网页试驾](https://morningside-after-rain.linyx1022.chatgpt.site/?view=drive114) · [UE 实机对照](https://morningside-after-rain.linyx1022.chatgpt.site/drive/#compare/cockpit) · [本地完整图集](output/wheel53/index.html)

本机双击 [Drive 114.command](Drive%20114.command)，在蓝色旅行车旁按 T。按 P 也能去西 113 街开敞篷车。两端都支持 W 起步、S 减速至倒车、A / D 转向、空格刹车、V 切换视角、T 停稳后下车。H 可以隐藏界面。

| 操作 | 本机 UE 5.8 | Web 版 |
| --- | --- | --- |
| 观察驾驶侧与乘客侧后视镜 | 驾驶座按住 Q / E | 按住 [ 或 ]，或点左镜、右镜 |
| 观察后方 | 按住 C 切到车外反向视角 | 按住反斜杠或点后视，近看车内镜 |
| 查看中控 | 按住 I | 按住 I 或点中控。设定路线后优先显示导航，出租车保留收音机 |
| 鸣笛 | F | K |
| 转头 | 移动鼠标，中键回正，滚轮调节 | 拖动，松开键或再点一次观察按钮回正 |

网页版用独立的 Three.js 车辆和角色。首页「114 街试驾」从路边坐进蓝色 SUV，原来的百老汇上车点仍可在地图选择。网页的 Q / E 保留转向灯操作。两套车型配置、角色、灯光和物理表现有差异。

本机的[车辆控制](output/hero44/Campus/Source/Morningside/Chassis53.inl)按车轮位置计算内外轮转角、滚动距离、轮胎受力和悬架起伏。六个前进挡和倒挡有独立传动比，当前限速和换挡逻辑下并非所有前进挡都能在这条街用到。驾驶座有[仪表与地图](output/hero44/Campus/Source/Morningside/Gauges53.inl)和[分时更新的三面镜子](output/hero44/Campus/Source/Morningside/Mirror53.inl)。碰撞用近似车身包围体，未模拟车壳变形。转速与载荷驱动合成声，未使用实车录音。仪表、动作和路面均为游戏模拟，夜间前挡风玻璃的反光偏亮。

```sh
# 在已恢复资源的 Mac 上重跑。可只传 roadster、estate、sport、suv、night、cruise、curb 或 contact
bash output/hero44/drive53.command
# 只验证已有捕获、音频和日志
bash output/hero44/drive53.command --verify-only
```

巡航测试从路边驶入车道后加速、制动、倒车、离车。另有树池旁受阻后挪车重试、与停放车辆接触后倒车脱离的测试。下车检查覆盖角色根节点、骨盆、碰撞体和渲染状态。图集的旧帧为修复前的本地保留画面，重跑 before 会使用当前版本的通用角色修复和旧驾驶模式。

## 沿 114 街穿过西奈山医院双连桥

[在线走到 114 街](https://morningside-after-rain.linyx1022.chatgpt.site/?view=sinai) · [UE 同机位对照](https://morningside-after-rain.linyx1022.chatgpt.site/amsterdam/#compare) · [网页版 116 街地铁](https://morningside-after-rain.linyx1022.chatgpt.site/line/)

本机双击 [114 St.command](114%20St.command) 或步行时按分号键。沿北侧人行道向东，从带有医院标志的连桥下穿过，经过 419 号门厅和第二座玻璃连桥。440 号门诊入口在街对面。往东走到蓝色汽车旁，按 T 上车，W 前进，空格刹车。车门被树池或路沿挡住时，先移到空处，停稳后再按 T。可用[本机图集](output/sinai52/index.html)核对路口、步行和驾驶过程。

网页用同一批建筑几何、道路和树池数据。按 M 搜索「医院」可选两处门厅、路口或路边车。网页人物、动作、材质、灯光、车流和信号周期由浏览器自己的引擎处理。网页看不到完整 UE 画面时，可在图集里拖动分割线对比 21 个固定机位。

### 位置、资料与限制

- 门厅参考[院方地址](https://www.mountsinai.org/locations/morningside/your-visit/locations)、[门诊中心](https://www.mountsinai.org/care/infusion-therapy/locations)及 OpenStreetMap 贡献者标注的 [419](https://www.openstreetmap.org/node/2796616477) 和 [440](https://www.openstreetmap.org/node/2764229398) 入口。440 号门厅向模型墙线对齐，位置与地图节点相差约 0.9 米。
- 六个旧建筑轮廓按 NYC 编号匹配后替换。街墙退台和开窗参考[历史建筑登记文件](https://npgallery.nps.gov/pdfhost/docs/NRHP/Text/100003934.pdf)和[双桥照片](https://www.enr.com/ext/resources/Issues/NewYork_Issues/2018/10-Oct/01-Oct/FIRST_4a_IMAGE-1_MSSL_Exterior.jpg?height=418&t=1538001013&width=800)。屋顶、连桥与坡面参考 [2017 年激光雷达点云](https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/laz/geoid18/9306/20170504_992232.copc.laz)。路面依据 [纽约市道路边界](https://data.cityofnewyork.us/d/i36f-5ih7)和 [2024 年航片](https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/NYC_Orthos_2024/MapServer/tile/20/393888/308859)。
- 建筑只开放街道侧，门厅与连桥内部不可进入。玻璃、涂装、立面窗距、细部高度和交通灯时间含估计。点云与原始地面使用同一时期的数据，二者的一致性不能代表实地误差。四条斑马线、树池和路缘通过游戏碰撞检查，未逐层测绘医院。

### 复核与导出

```sh
# 在已有资源的 Mac 上重跑步行、驾驶和新旧场景
bash output/hero44/amsterdam52.command
# 核验已有的日志、图像、相机参数和数据包
bash output/hero44/amsterdam52.command --verify-only
# 仅导出医院外壳、连桥、交通灯、树池围边及其碰撞
uv run --frozen python -B output/hero44/export52.py output/sinai52/sinai52.bin
```

[点云核对](output/hero44/survey52.py)、[旧楼逐面匹配](output/hero44/retire52.py)和[道路生成](output/hero44/avenue52.py)脚本使用本地资料目录。运行 views 测试时，WriteStreet52 开关把模型面写入 Campus/Saved/Street52.raw，供导出工具读取。人物、车辆、游戏包、实机图和原始地理数据均留在各自的资源库中。

## 从 116 街地铁口回校园

双击 [116 St.command](116%20St.command)，或在步行时按 L，来到 Broadway 东侧的哥大站。下楼进站后，按 Downtown 标识走到西侧站台，可以搭 1 号线去 110 街。在[本机实机图集](output/college51/index.html)里可以看站厅、乘车过程和出站后的两条步行路线。选择「同机位对照」可拖动滑杆查看 12 处街景的变化。仓库只保存查看器和生成脚本。

| 出站后的方向 | 走法 |
| --- | --- |
| 往北去 Barnard Hall 和 Earl Hall | 在 116 街等过街信号，走到 Broadway 西侧。沿 Reid Hall 北行，进入巴纳德学院正门。回到人行道后，在 117 街过街，沿 Earl Hall Gate 台阶上到哥大校园。 |
| 往南去书店和 Lerner Gate | 沿 Broadway 东侧经过校门、M104 站牌和 115 街单向出口。书店雨篷北边是 Lerner Gate，可从这里进入校园。 |

站口步行小地图按街区放大，红色 1 标记四个双向入口，EXIT 标出单向出口。WALK、CLEAR 和 WAIT 分别对应游戏里的起步、倒计时和等候阶段。进站到站台后，小地图切到乘车界面。游戏中的信号、等待时间和车流不能用于现实出行。

- [西北角](output/hero44/Campus/Source/Morningside/Barnard51.inl)按[巴纳德学院地图](https://barnard.edu/visit/campus-map)、[宿舍资料](https://barnard.edu/reslife/housing-options/sulz-tower)和 [2017 年激光雷达数据](https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/laz/geoid18/9306/20170504_992232.copc.laz)区分 Brooks、Hewitt、Reid 和 Sulzberger。[正门与 Barnard Hall](output/hero44/Campus/Source/Morningside/Portico51.inl)参考[门前照片](https://www.columbiaspectator.com/news/2026/04/13/barnard-to-implement-new-student-information-system-as-first-step-in-the-bigger-picture-of-institutional-streamlining/)及[历史建筑记录](https://nationalhistoricalregister.com/new-york/manhattan/students-hall-03001150/)。校名门楣、柱头、门窗及前院种植含手工估算。
- [西南角 The Rexor](output/hero44/Campus/Source/Morningside/WestBank51.inl)参考纽约市地标保护委员会的[街区报告](https://s-media.nyc.gov/agencies/lpc/lp/2584.pdf#page=150)和[临街店面图纸](https://www.nyc.gov/assets/lpc/downloads/pdf/presentation-materials/20170523/600-West-116th-Street.pdf)。东侧将 Earl Hall Gate、[哥大书店](https://lernerhall.columbia.edu/content/buildingdirectory)及 Lerner Gate 的门面带入 UE。店铺陈设和招牌未逐一核实，书店、商铺、宿舍及教学楼的新增立面不提供室内参观。
- 两个 [M104 候车亭](output/hero44/Campus/Source/Morningside/Furniture50.inl)参考[纽约市交通局候车亭清单](https://data.cityofnewyork.us/Transportation/Bus-Stop-Shelters/t4f2-8md7)中的 MN0345 和 MN0346。经纬度只有四位小数，位置结合路缘宽度调整。公交暂不可乘。116 街与 117 街的过街信号共用游戏时钟，新增 20 名行人复用已有动作和服装。
- 运行 `bash output/hero44/college51.command` 可生成本版图集和游戏日志，追加 `--verify-only` 可离线复查。可单独运行 `views` 街景、`inside` 站内、`hall` 北行、`shops` 南行、`stairs` 五个开口、`trip` 南下列车、`back` 北上列车以及 `walk` 110 街路口。北行和南行均从站口连续行走。楼梯测试会在每条独立路线起点定位。所有游戏测试关闭声音。
- 重建入口资源需已有 `output/ue-cathedral36/scene.json`、`output/relief/grade.npy` 及原场景输入。运行 `uv run --frozen python -B output/hero44/campus51.py`。验证本地资源时还可以用 `uv run --frozen python -B output/hero44/assets.py --check --studio` 一并核对角色工程。

## 在 Broadway 与 110 街路口散步

双击 [110 St.command](110%20St.command) 从 Cathedral Parkway 东北口出发。沿 Westside Market 的果蔬摊往南走，过街到 H Mart，右转穿过 Broadway，走到中央绿带的木椅前按 E 坐下。按 V 切换视角，鼠标环顾，再按 E 站起。走到路西的地铁口，沿人行道往北可以回到哥大。游戏中的行人信号与南北向车流共用一个 60 秒周期。

打开[本地实机图集](output/broadway50/index.html)，在「前后对照」里拖动分隔线，比较同一台相机拍到的两版东北口。图像由本地 UE 渲染，Git 只保存查看器。对照需要保留上版的 `output/rail49/views/cathedral.png`。

- [地面](output/hero44/avenue50.py)覆盖 110 街至 117 街一带约 38,492 平方米。将[纽约市车行道边界](https://data.cityofnewyork.us/d/i36f-5ih7)叠加到已有地形，按[纽约市 2024 年航拍](https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/NYC_Orthos_2024/MapServer)校正 110 街的过街位置。坡道高度、路面磨损及其余路口的标线含估算。地铁的八处地面开口继续使用原有裁剪和碰撞。
- [东北角](output/hero44/Campus/Source/Morningside/Corners50.inl)参考 [PBDW 建筑师项目资料](https://www.pbdw.com/broadway-110)、[楼层与外观说明](https://www.cityrealty.com/nyc/morningside-heights/110-bway-545-west-110th-street/review/31401)和 2017 年点云中的屋顶高度，重建七层基座和后退的四层玻璃外墙。其他三个街角在原有楼体上细化，越过路口后仍有简化街区。[Westside Market](https://wmarketnyc.com/location/2840-broadway/) 和 [H Mart](https://cufo.columbia.edu/news/three-new-retail-tenants-opening-morningside-heights) 等店铺只做临街展示，未核实的室内不开放。
- [绿带](output/hero44/Campus/Source/Morningside/Mall50.inl)沿用场景树木清单的 37 处树位，参考 [Broadway Mall Association](https://broadwaymall.org/about/) 的街景。花坛边缘、树枝、26 张可坐的木椅和街道家具是游戏布置。[灯杆](output/hero44/Campus/Source/Morningside/Signals50.inl)参考 2017 年点云。灯时、车速和人流由游戏模拟。110 街有 M4、M104 站牌及南行候车亭，公交车尚未运行。新增背景车辆不能接管，仍可使用原有出租车和可驾驶车辆。

在有本地资源的 Mac 上运行 `bash output/hero44/broadway50.command` 可重新生成图集并验收街区。传入 `views`、`walk`、`rest`、`down`、`up`、`stairs`、`trip` 或 `back` 可分别检查实拍、四角步行、逐椅坐起、南北驾驶、116 街楼梯和双向列车。加 `--verify-only` 只复查日志和图片。长椅测试逐一定位到椅前，驾驶测试只设置初始车位，步行路线从游戏出生点开始。测试关闭声音。

运行 `uv run --frozen python -B output/hero44/avenue50.py --audit` 可直接读取游戏使用的地面文件，和简化前的市政道路矢量双向采样比对。约 2.90 公里路缘共取 38,328 个样本，最大平面偏差约 3.20 厘米。两者使用相同的坐标转换，这项检查只衡量建模时的转换损失，无法验证现实中的定位、标高或道路变化。

重建地面需在根目录运行 `uv run --frozen python -B output/hero44/avenue50.py`，本地输入为 `output/street-trees/roadbed.geojson.gz` 和 `output/ue-cathedral36/district.dat`。在 Campus 的 UE Python 中运行 [paving50.py](output/hero44/paving50.py) 可重建材质。直接游玩只需要清单中的已生成文件。

## 乘 1 号线往返哥大和 Cathedral Parkway

| 从哪里出发 | 去哪个站台 | 如何出站 |
| --- | --- | --- |
| [116 St.command](116%20St.command) 或按 `L` | 先到站厅，走到西侧的 Downtown 站台 | 到 110 街后，从 Broadway 西北口上街 |
| [110 St.command](110%20St.command) 或按 `\` | 东北口和东南口都接 Uptown 站台 | 到 116 街后，沿楼梯上站厅或走 115 街单向出口 |

在站台上按小地图的白色标记找车门。标记变绿后用 WASD 走进去。等车提示出现时，按 E 可以跳过一段等待。按 V 进入第一人称可以沿过道走到下一组车门。车厢图上方朝北，红色标记表示车门关闭，绿色表示可以下车。车门遇到人时会等候，到终点后列车会等你下车。110 街两侧站台各有闸机，换向要先上街。

- [110 街入口](output/hero44/Campus/Source/Morningside/Access49.inl)结合 [MTA 三个出入口](https://data.ny.gov/resource/i9wp-a4ja.json?station_id=308)、2017 年激光雷达点云中的灯球和站牌定位。西北、东北、东南三处楼梯上沿中点与 MTA 记录点的平面距离分别约为 1.76、1.35、1.38 米。两种资料采用的参考点不同，差值不能解释为测量精度。[站台](output/hero44/Campus/Source/Morningside/Cathedral49.inl)的壁面色带、站名字牌、瓷砖柱和延长段参考了[站内照片](https://commons.wikimedia.org/wiki/File:Cathedral_Parkway_110th_Street_IRT_Broadway_003.JPG)与[站点布局](https://en.wikipedia.org/wiki/Cathedral_Parkway%E2%80%93110th_Street_station_%28IRT_Broadway%E2%80%93Seventh_Avenue_Line%29)。
- [两个站台的中心](output/hero44/Campus/Source/Morningside/Line49.h)按 OpenStreetMap 的站台轮廓估算。游戏中的中心间距约 455 米，116 街站台中心较上一版向南调整约 29 米，街面入口保持原位。地下标高、坡度、通道尺寸和设备位置为估算。
- [车厢](output/hero44/Campus/Source/Morningside/Cabin49.inl)参考 [R62A 实车内景](https://commons.wikimedia.org/wiki/File:R62A_1_Train_Interior.jpg)，车门、立杆和座位布局适配角色的碰撞体。两站之间的[运行过程](output/hero44/Campus/Source/Morningside/Service49.inl)约 43 秒。列车声音和时刻由游戏模拟。目前只支持这两站间乘车，未实现票务、坐下或跨车厢通行。
- 运行 `bash output/hero44/ride49.command` 可在已恢复资源的 Mac 上生成[本机实拍图集](output/rail49/index.html)，并测试两站双向步行、登乘、门槛等候、终点留车与三个 110 街出口。使用 `views`、`south`、`north` 或 `east` 参数可单独运行。加 `--verify-only` 可复核已有日志和图像，无需再次启动 UE。画面测试关闭声音。运行 `uv run --frozen python -B output/hero44/line_check49.py --strict` 核对本地测绘数据，只有源码时可改用 `--facts-only`。

### 116 St – Columbia University 站

双击 [116 St.command](116%20St.command) 可从 Broadway 的哥大一侧出发。在已有游戏里，步行时或打开地图后按 L 到同一处。沿绿灯楼梯下到站厅，穿过闸机。东侧站台通往上城，西侧通往下城。两边各有两段楼梯连接站厅。上城站台南端另有一条单向通往 115 街的出口。Shift 控制快步，V 可在狭窄楼梯上切换视角。

- 五处地面开口采用 [MTA 出入口数据](https://data.ny.gov/resource/i9wp-a4ja.json?station_id=307) 区分通行方向，结合 2017 年激光雷达灯球与站牌点位、[纽约市车行道数据](https://data.cityofnewyork.us/d/i36f-5ih7) 和 OpenStreetMap 校准。[现场照片](https://www.columbiaspectator.com/spectrum/2024/08/19/your-guide-to-navigating-morningside-heights/)用于辨认栏杆、站牌与灯柱。广告是原创图案。115 街的灯色、文字和开门方式属于游戏还原。
- [站台](output/hero44/Campus/Source/Morningside/Platform48.inl) 参考[纽约市地标保护委员会报告](https://s-media.nyc.gov/agencies/lpc/lp/1096.pdf)、[站台照片](https://commons.wikimedia.org/wiki/File:116th_Street_Columbia_University_IRT_006.JPG)、[楼梯档案](https://www.loc.gov/pictures/item/ny0387.photos.120138p/)和[站厅照片](https://commons.wikimedia.org/wiki/File:ColumbiaStation1.13.08ByLuigiNovi3.jpg)。瓷牌、柱头和校徽为简化造型。地下深度、楼梯级数、站厅尺寸、闸机排列和 115 街通道转折是估算，不能据此导航。
- [列车](output/hero44/Campus/Source/Morningside/Train48.inl) 按 [R62A 参考资料](https://data.ntsb.gov/Docket/Document/docBLOB?FileExtension=pdf&FileName=R-62A+FAMILIARIZATION+Conductor+induction+hand+out-Rel.pdf&ID=17890526#page=1) 调整到场景净空。外侧两股轨道各有一列十节编组，中间轨道留空。每节车厢靠站台的一侧有三组双扇滑门。

运行 `bash output/hero44/station48.command` 会检查本地资产和出入口参考数据，在 UE 游戏里拍摄 20 个位置，测试四条往返路线、115 街单向出口和站台边缘。结束后打开[本机实拍图集](output/station48/index.html)，用左右键切换。仓库只保留图集模板。验收脚本关闭音频。位置检查可以单独运行 `uv run --frozen python -B output/hero44/station_check.py --facts-only`，不依赖大型场景文件。

重新生成站牌字形时在项目根目录运行 `uv run --frozen python -B output/hero44/type48.py`。材质生成脚本为 [station48.py](output/hero44/station48.py)，在 Campus 工程的 UE Python 中执行，复用已有混凝土贴图。常规游玩无需重建。

## Low Steps 的步行和停步

从出生点朝图书馆走，沿铜像左侧或右侧上楼。正常速度会随台阶进深调整，按住 Shift 可快步上下。中途松开方向键，角色会把脚落回石面。平地跑步保留腾空阶段。

三段共 43 级，来自当前场景网格和历史标高拟合，实际校园的每一级仍待实测。角色胶囊沿连续坡面移动，双脚按石面高度和鞋底形状单独定位。靠近铜像基座、扶手以及横向移动时，逐级动作会逐渐减弱。

- [步态和支撑腿](output/hero44/Campus/Source/Morningside/Steps45.cpp) 按人物移动距离计算落点，用角色本身的腿长解算膝盖、脚踝和骨盆。
- [鞋底接触](output/hero44/Campus/Source/Morningside/SoleContact45.inl) 在动画混合后检查鞋尖、鞋跟和地面装饰层。
- [场景导出](src/ue_steps19.mjs) 会保留两侧挡土墙。旧场景缺失的内侧墙面由 UE 读取时补齐。
- `bash output/hero44/steps.command` 会进行两趟含停步的步行和两趟快步测试，写入本机 `output/steps45/`。步行覆盖广场到门廊全程，快步的连续支撑要求只用于阶内。四趟均检查挡土墙碰撞。

[检测脚本](output/hero44/footcheck.py) 独立读取渲染网格，将鞋体顶点和穿过石材倒角的网格边投影到踏面。按 30 Hz 测试，鞋跟与前掌须在同一级连续贴地至少 5 帧，稳定区滑移不超过 2 厘米，穿入不超过 1 厘米，支撑脚间隙不超过 1.5 厘米。静止起点载入后的短暂下落单独报告。测试覆盖固定直行路径，转身、斜向和自由跳跃仍需另测。

## Low Plaza 的石材、绿化和门廊

运行 `"./Play Hero.command"` 后，从广场朝 Alma Mater 走，上台阶到 Low Library 正门。接近时两扇铜门自动开启，停在门槛上时保持开启，离开后合拢。这是游戏交互设计。门内沿用已有的简化场景，本次没有增建未经核实的房间。要查看夜间照明，可用 `HERO_HOUR=21.12 "./Play Hero.command"` 启动。

- 参照[哥大 2026 年广场修缮记录与完工照片](https://operations.cufo.columbia.edu/news/columbia-university-completes-full-renovation-low-plaza)重做红砖人字铺装、顺铺边框、浅色石面和 McKim 纪念石。对照[上段台阶修复资料](https://designconstruct.cufo.columbia.edu/content/low-steps-restoration-between-alma-mater-and-low-library)，按场景中已有的 739 块踏步分别处理石纹、倒角和竖面，修复东侧扶手下方的缺面。石块数量、砖缝、题字尺寸及位置来自模型与照片估算。
- [树冠生成](output/hero44/Campus/Source/Morningside/Garden46.inl) 沿用场景树位，补充近处的侧枝和细叶。[照明](output/hero44/Campus/Source/Morningside/Light.cpp) 根据游戏时间调节柱廊、台阶与铜像附近的灯光。树形和灯位未经现场测绘。
- 在已有本地资产的工程里运行 `bash output/hero44/plaza46.command`，再打开 [output/plaza46/index.html](output/plaza46/index.html)。脚本以同一时刻和机位分别采集关闭本轮改动的版本（`-Classic46`）与当前版本，共 21 对截图，另测门廊往返。拖动分界线比较，按 A 或 D 切换。GitHub 只保存页面模板，截图和日志留在本机。
- [几何检查](output/hero44/quarry_check.py) 读取原始场景网格。[画面和门廊检查](output/hero44/plaza_check.py) 核对截图序列、加载日志和门扇碰撞。两者均无法验证校园实景精度。

重新制作本轮资产时，在现有 Campus 工程的 UE Python 中分别运行 `output/hero44/` 下的 `leaves46.py`、`mineral46.py` 和 `clouds46.py`。前者读取 `output/leaf-garden/` 下的 `oak-fine.png` 和 `cherry.png`。后两者读取 `output/plaza46/` 下的 Poly Haven CC0 [花岗岩贴图](https://polyhaven.com/a/granite_tile_03)（2K 的 `granite_diff.jpg`、`granite_nor_dx.jpg`、`granite_rough.jpg`）和 [4K 日间天空](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky)（`Sky46.hdr`）。另在工程根目录运行 `uv run --frozen python -B output/hero44/dedication46.py` 生成题字网格。常规游玩不需要重做这些资产。

## 角色与回归测试

- 现有主角是虚构的青年林屿。用 `assets.py --check --studio` 同时核对可编辑的角色源工程。正常游玩和测试无需重新提交角色。
- 要制作新角色，在空白 Studio 副本中用 UE Python 先执行 `study.py`，再执行 `create.py`。后者需要 Epic 登录，并会向 Epic 提交角色以生成绑定和贴图。只有显式设置 `MORNINGSIDE_EPIC_RIG=1` 时才允许执行。已有角色会阻止重复创建。
- 在该工程中执行 `mask.py` 生成服装遮罩，再同步 `Content/MetaHumans` 和 `Content/Movement` 内新增的材质到 Campus，保留原有动作数据。确认改动后运行 `assets.py --write` 更新资源摘要。
- `bash output/hero44/smoke.command` 会依次运行近景、步行和驾驶，更新本地测试截图、日志及校验记录。脚本会检查眨眼、头身同步、上下车状态、碰撞恢复和行人地面高度。仍需人工查看衣物穿插、接触动作和画面观感。

## 数据来源

几何工具参考了 OpenStreetMap 贡献者的地图数据（ODbL）、纽约市公开建筑模型、激光雷达测量和校方公开资料。各工具保留相应来源说明。Unreal Engine、MetaHuman、第三方模型与素材按各自许可使用。请在本地保留原始授权和署名。
