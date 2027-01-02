# 从空目录开始，或接续已有检查点

在项目根目录运行。把 SKILL 设为加载本技能的目录，RUN 选项目已有规格目录或独立的版本目录。状态只写在 RUN。不要把私人证据或检查记录打包到公开页面。

```sh
SKILL="$PWD/tools/device-3d-replica"
RUN=specs/device/variant
python3 "$SKILL/scripts/replica.py" init "$RUN" --device "实际型号和版本"
python3 "$SKILL/scripts/replica.py" status "$RUN"
```

只初始化一次。仅调研时可用 `python3 "$SKILL/scripts/replica.py" status "$RUN" --stage research` 检查到研究阶段，后续未实施不算失败。以后先执行 status，再打开 replica.json 和对应的项目依据。非零退出会指出首个失效阶段或缺失内容。每阶段只在实际完成后执行一次 record。记录前可继续独立问题，不能跳过依赖。只用受信项目及解释器。

## 1　找证据并作判断

在 replica.json 填 states（工作或拆卸状态数组）。items 初始六行是检索问题，按实际设备增减、拆细为稳定 ID。一个子系统有不同证据强度时分行，例如分别记录电机位置、减速级数和齿数。不要用一个“机械结构已查”覆盖整条链。sources 是实际读过的来源映射，locator 精确到原始地址、项目相对路径或获准的附件标识和图页、时间码。一个来源可支撑多行。检索失败写在项目记录，不能作为实物证据。

下面是结构示例，使用时换成实际观察。详细图册、冲突、测试步骤放项目规格，字段可引用对应行号。

```json
{
  "states": ["闭合", "开盖"],
  "sources": {
    "E1": {"locator": "refs/side.jpg 左下铰轴", "version": "同版", "fact": "盖内衬固定在铰轴活动侧"}
  },
  "items": {
    "lining": {
      "question": "开盖时内衬随谁转动？",
      "decision": "direct", "sources": ["E1"], "finding": "按盖板子件制作",
      "limit": "", "nodes": ["Door"], "test": "开合中段内衬相对盖板无位移"
    }
  },
  "research": {"note": "已报告可确认的归属及无法量测的厚度", "files": ["sources.md"]}
}
```

- direct 表示同版直接支持。inferred 要写出约束、替代解释、可推翻条件和影响。absent 需要能观察完整空位的直接反证，nodes 可列禁止出现的历史组名。这三类都填来源及 finding。
- defer 表示查过仍无法确定，limit 写尝试、影响和重启条件。out 表示超出用户范围，limit 写理由。除 direct 外都要填 limit。保留已知端点或外形时另开一条受支持的实施项。深挖方法见 [研究](research.md)。
- 各阶段对象均填 note 和非空 files 数组。相对路径从 RUN 解析。引用实际产物，尽量使用阶段独立文件，避免后期追加笔记导致早期文件的摘要变化。不要引用 replica.json 或 checkpoints.json 自身。记录 research 前必须已经给出评估，用户要求只评估时到此结束。

## 2　按阶段记录

```sh
python3 "$SKILL/scripts/replica.py" record "$RUN" --stage research
```

完成后分别将最后一个参数换成 design、blockout、build、review。不要循环自动签完各阶段。

1. design 填 direct / inferred 各行的 nodes（最终 GLB 根下直接分组原名数组，允许多行指向同一组）和 test。子级、路径、装配归属及公差写设计文件。每个纳入检查的组都要能反查依据。按实物和设计决定数量，避免把导出清单原样当成设计。
2. blockout 关联实际粗模或固定机位渲染及检查记录。写清留出的对照视角、可见层序、拆出和留置结果。分件有争议时先隔离再看余下机身。
3. build 关联生成源码、入口和必要的构建记录。outputs 必填 glb、root 和 count（当前范围的非空直接分组数）。在安装 three 的项目根运行。参考 [工具](tools.md)；命令会执行 GLB 检查，核对两向清单并将实际 inventory 存入 checkpoints.json。
4. review 打开最终入口，按各行 test 复验，在每条实施项新增 result 写实测与定位，只有通过才设置布尔 passed 为 true。review.files 关联同角度对照、独立视角、动作与回归记录。未通过时留在当前阶段修正，不能把范围内失败改成 out。推定通过只表示满足已列约束。

outputs 示例，删除不适用的可选键。blend 参与版本核对，motion 为 true 时用装有 bpy 的 Python 复验该文件的直接子组运动，根名须一致。html 仅适用于 script 内 gzip + Base64 嵌入。其他入口放 build.files，另在浏览器核对。exclude 是按组名排除的正则，先核实被排除名单，避免把工作件排除。多个附件组合用独立范围逐一检查，保留全量盘点。

```json
{"glb":"../../../Resources/models/Demo.glb","root":"Demo","count":2,
 "blend":"../../../Resources/models/Demo.blend","motion":true,"frames":[1,40,80],
 "html":"../../../index.html","exclude":"^Spare"}
```

## 3　复验和恢复

```sh
python3 "$SKILL/scripts/replica.py" verify "$RUN"
```

build 和 verify 启用 motion 时可追加 `--bpy /path/to/python`。status 只检查计划、引用文件和记录的摘要。verify 还会重跑自动检查。入口、模型或证据发生变化会使相应记录和后续记录失效。先定位变化，按受影响项复验，再依次更新记录。保留旧判定与失败截图在项目规格。改回完全相同的输入可复用原记录。检查点用于恢复工作，不提供独立签名或防篡改保证。

查错时区分“有记录”和“事实成立”。脚本不访问网络、不解读照片、不推断缺失齿轮，也无法判断一段说明是否真实。它核对声明的组、文件、检查状态与变化。即使全部通过，也须单列推定、暂缓及脚本未覆盖的风险。
