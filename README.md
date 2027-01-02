# device-3d-replica

中文 | [English](README.en.md)

面向各类编程智能体（Coding Agent）的数码设备三维复刻技能。可根据实物资料制作或修正指定型号的相机、镜头、掌机和音频设备模型，也可检查已有模型的外形、装配关系和运动。

## 建模工作流

先查阅同版本的实拍、维修手册和拆机视频，确认外壳分件、内部结构和传动关系，把已确认、推定和未知的细节分别写进规格。再用粗模检查比例和装配位置，在 Blender 中细化模型，最后对照实物核验外观、拆解和复位。

Skill 提供[建模与验收工具](references/tools.md)。完整的 GLB 项目可用[工作流脚本](references/harness.md)记录各阶段的检查点。补充资料或修改模型后，可以从受影响的阶段继续。建模软件需另行安装。

## 演示

以下截图来自使用这一方法制作的 **Break The Camera** 项目，展示 Minolta TC-1 模型的整机、有序拆解和爆炸视图。截图用于展示呈现方式，并不代表所有细节都经过实物测量或验证。本仓库不包含该项目的模型和网页。

| 整机模型 | 有序拆解 |
| --- | --- |
| ![Minolta TC-1 整机模型](assets/tc1-assembled.jpg) | ![Minolta TC-1 有序拆解](assets/tc1-disassembled.jpg) |

![Minolta TC-1 爆炸布局](assets/tc1-exploded.jpg)


## 适合做什么

- 查找同一型号和版本的规格、维修资料、拆机照片及视频，记录出处和证据缺口。
- 把尺寸、组件归属、装配顺序、运动和验收视角整理到项目规格中。
- 根据照片校准模型视角，检查轮廓、接缝、零件关系和局部动作。
- 制作交互式拆解时，按装配、有序拆解、完整爆炸三个状态设计和检查。
- 用户指出局部错误后，回查相邻件和同类问题，并记录可复用的检查方法。

适用于 Blender、GLB 或 Three.js 等工作流；具体使用哪些工具取决于项目。纯概念设计或单张图片修饰不需要用这个 skill。

## 安装与使用

任何能读取项目文件的编程智能体都可以按 [SKILL.md](SKILL.md) 工作。支持自动发现技能的工具也可以按其约定安装整个目录，并使用该工具的调用方式。

通用做法是在项目根目录运行以下命令，然后让智能体直接读取文件。

```sh
git clone https://github.com/jacl2010/device-3d-replica-skill.git tools/device-3d-replica
```

```text
请阅读 tools/device-3d-replica/SKILL.md，按其中的工作流复刻附件中的相机。
先根据同版本实拍和拆机资料评估外观与内部结构，再整理规格、建模并验证拆解和复位。
```

如果技能放在其他目录，替换示例路径即可。在线检索、读图和运行脚本分别需要相应的工具与权限。

## 仓库内容

- [SKILL.md](SKILL.md) 是工作流入口。
- [references/](references/) 包含阶段指南、规格模板和[检查点用法](references/harness.md)。
- [scripts/](scripts/) 提供建模、拆解和验收工具，依赖见[工具说明](references/tools.md)。
- [agents/openai.yaml](agents/openai.yaml) 仅提供可选的 OpenAI 界面配置，其他智能体可忽略。

对照脚本使用 Python 3。先在渲染器中匹配取景，再运行：

```sh
python3 tools/device-3d-replica/scripts/compare_views.py reference.jpg render.png compare.html
```

在浏览器中打开生成的页面查看全图和叠加效果。脚本不能判断零件的真实结构，也不能代替剖面和运动检查。

## 关于精度

复刻精度取决于能找到的同版本资料、测量数据和实际核验。照片中的估算和缺证部分需要在项目中注明；没有完整测量和公差验证时，不能宣称与实物完全一致。

## License

[MIT](LICENSE)
