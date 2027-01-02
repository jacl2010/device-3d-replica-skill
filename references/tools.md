## 可复用工具

先查看项目已有实现。新项目可把 [device_mesh.py](../scripts/device_mesh.py) 复制到建模入口旁，保留许可头。已有项目只补缺少的功能，避免覆盖已有工具。以下命令在项目根目录执行，`SKILL` 指向本技能的绝对目录。报告写到项目验收目录。

### Blender 建模与导出

用独立的 Blender 4.5 Python 进程（已验证 bpy 4.5.4）运行下例。第一步会清空当前进程的场景，禁止在正在编辑的会话执行。模块只接受未保存的空场景。每次进程只导出一次，使用新的输出名或目录，已有同名文件会报错。

```python
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
import device_mesh as m

m.root.name = "Demo"
body = m.part("Body", "底板", 0, 0, 0)
m.plate(body, m.steel, m.rect(0, 0, 80, 45, 4), 0, 3, .25,
        holes=[m.circle(0, 0, 10)])
dial = m.part("Dial", "旋钮", 0, 0, 45)
pivot = m.node("Pivot", dial, (0, 0, 4))
m.ring(pivot, m.brass, 0, 0, 4, 12, 9, 3)
m.text(pivot, "A", 0, 10, 5.51, 1, 1)
m.export("Demo", "Resources/models")
```

- 按正面观察，毫米坐标 X 向右、Y 向上、Z 朝观察者。先在装配姿态用全局坐标建几何和枢轴。`part` 最后三个数是爆炸位移。用 `node` 组织随动件。可用 `box/disk/plate`、`lathe/ring/glass_element`、`wire/screw/text`。旋转剖面为半径与轴向偏移。孔边倒角须小于板厚一半，另查孔间净距。
- `export` 保存可编辑的两端姿态动画和摄影棚到 .blend，随后按父节点和材质合批，输出以米计的静态 GLB，保留毫米位移 extras。仅适用于该模块创建的单材质几何，不保留 UV 和贴图。可用 `view`、`exploded_view` 指定 Blender 坐标机位。项目自行确定分层位移、交互和机型特例。

### 交付物检查

```sh
node "$SKILL/scripts/check_glb.mjs" Resources/models/Demo.glb --count 2 > inventory.json
python3 "$SKILL/scripts/check_motion.py" Resources/models/Demo.blend Demo --frames 1 40 80
```

- [check_glb.mjs](../scripts/check_glb.mjs) 从当前项目加载 three（已测 Node 24、three 0.188）。用于无纹理、未压缩的静态 GLB。按世界变换和实际顶点输出各直接子组与整体的毫米包围盒、空组和位移。用 `--root Demo` 指定 Three.js 节点，`--exclude '^(Spare|Stand)'` 按组名排除停放件，核对报告中的排除清单。可选 `--html index.html` 在 script 标签内寻找 gzip + Base64 数据并解压逐字节核对。空组、数量不符或指定网页未匹配时返回非零。组数不能直接当作可拆件数，字节匹配不证明网页选中了正确模型。
- [check_motion.py](../scripts/check_motion.py) 用装有 bpy 的 Python 只读打开可信源文件，参数为文件和根对象名。默认取首、中、末帧并返回首帧，报告直接子组运动数、未动名单及世界矩阵元素最大回位差。未采到运动或回位差超过 1e-6 时返回非零。仍需核对预期随动名单、路径、碰撞和网页交互。

### 同角度对照工具

有可用的本地实拍和渲染时，可用随附的 [compare_views.py](../scripts/compare_views.py) 生成离线对照页。路径相对本技能目录，输出写到当前任务的工作目录。只用有权使用的素材，含私人照片的页面留在本地。

```sh
python3 "$SKILL/scripts/compare_views.py" reference.jpg render.png compare.html
```

先在渲染器里匹配相同取景。用页面核对全图，再叠看边沿、缝隙和独立检查点。画幅不一致时回到渲染器调整。工具不会替你认定零件是否存在、凹凸是否正确，也不替代剖面和运动验证。

### 传动建模和局部回归

仅当证据支持外啮合直齿轮时使用。先从负载和输出端向中间追查，按拆掉桥板前后、端视与侧面图分清同轴复合轮、邻层和留置件。无法确定中间级时只建可证部分。示意齿数、模数或运动比写明推定，不能用计算值反证实机。

```python
# 仅演示参数，实际值来自项目设计。两个五元组在共同轴平面表示 u、v、轴向中心、齿数、齿宽。
a, b = (0, 0, 0, 20, 2), (15, 0, 0, 10, 2)
print(m.check_spur_pair(a, b, module=1, tolerance=.01))
m.spur(g, m.steel, (0,0,0), 20, 1, 2, 1)
m.spur(h, m.steel, (15,0,0), 10, 1, 2, 1, phase=m.pi/10)
```

g、h 是事先创建的两个枢轴节点，中心坐标为全局毫米，孔参数为半径，phase 为弧度。配对检查只适用于同模数、平行轴、无变位外啮合，输出轴距误差、齿宽重叠与理论从动转速比。近似齿形仅供展示。仍需在实际网格检查齿相、背隙、碰撞、旋向和支承。复合轴同转，分支按级追到负载。

局部修改前运行 check_glb.mjs 保存基线 JSON。改后同一范围加 `--baseline before.json --allow '^(Door|Hinge)$'`，列出组增删与任一轴边界变化超过 0.001 mm 的组，未授权变化返回非零。该阈值只过滤数值噪声。也可在 outputs 设置 baseline 和 allow。只放行本次明确修改的件。包围盒相同仍需查孔、凹凸与局部轮廓。

### Three.js 三段拆解

在 Blender 按设计给直接总成设置 `g['layer'] = [dx,dy,dz]`。part 已写入 explode。两者均为相对装配基准的父坐标位移，固定件也显式填零。按安装轴独立设计 layer。先用既有网页实现。新建时可复制 [assembly.mjs](../scripts/assembly.mjs) 到网页源码，加载 GLB 后传入设备根对象（非外层 Scene）。

```js
import {assembly} from './assembly.mjs'
const sample = assembly(root)
sample(0, 1) // 分层终点
sample(1, 1) // 爆炸终点
sample(2, 1) // 回装终点
```

实际动画每段用 requestAnimationFrame 输入归一化进度，按钮按 0、1、2 对应 DISASSEMBLE、BREAK、ASSEMBLE，段内锁定，段尾停留。保留相机操作。以根的直接子组作为拾取归属，隔离后再次点选恢复。可用第二参数传入按组返回 {layer, explode} 的函数处理附件。切换附件前恢复原基准并重新采样。工具只负责平移，旋锁、延迟、避让、交互和渲染由项目按实机实现。不能把世界米坐标和根下毫米位移混用。
