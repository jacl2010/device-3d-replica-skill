# device-3d-replica

中文 | [English](README.en.md)

一个用于数码设备三维复刻的 AI agent skill。它适合根据实物资料制作或修正指定型号的相机、镜头、掌机和音频设备模型，也适合检查已有模型的外形、拆解关系和运动。

这个 skill 不包含建模软件或现成模型。它给 agent 一套工作方法：先查资料、评估能还原到什么程度，再写项目规格、建模，并从最终交付物回头核对实物。资料不足时，把确认、推定和未知分开记录。

## 演示

以下截图来自使用这一方法制作的 **Break The Camera** 项目，展示 Minolta TC-1 模型的整机、有序拆解和爆炸视图。截图用于展示呈现方式，并不代表所有细节都经过实物测量或验证。本仓库不包含该项目的模型和网页。

| 整机模型 | 有序拆解 |
| --- | --- |
| ![Minolta TC-1 整机模型](assets/tc1-assembled.jpg) | ![Minolta TC-1 有序拆解](assets/tc1-disassembled.jpg) |

![Minolta TC-1 爆炸布局](assets/tc1-exploded.jpg)

### 同一机位检查取景器转角

[打开 Hasselblad XPan 演示](https://jacl2010.github.io/Break-The-Camera/#xpan)。下图是两版模型的渲染。只看机背，很难判断目镜旁的深色围边在哪里结束。换到同时看见侧面和机背的角度，就能看出旧版在转角处露出了一段金属。修正后围边绕过圆角，目镜和同步插座仍可独立拆下。

| 修正前 | 修正后 |
| --- | --- |
| ![侧板与目镜之间露出金属转角](assets/xpan-corner-before.jpg) | ![围边从同步插座延续到目镜](assets/xpan-corner-after.jpg) |

复查分两步。先在同一机位比较轮廓，再核对整机尺寸和其他零件的位置。交互模型还要从装着附件和已卸下附件两种状态分别走完拆装循环，检查复位后保留了什么。

## 适合做什么

- 查找同一型号和版本的规格、维修资料、拆机照片及视频，记录出处和证据缺口。
- 把尺寸、组件归属、装配顺序、运动和验收视角整理到项目规格中。
- 根据照片校准模型视角，检查轮廓、接缝、零件关系和局部动作。
- 制作交互式拆解时，按装配、有序拆解、完整爆炸三个状态设计和检查。
- 用户指出局部错误后，回查相邻件和同类问题，并记录可复用的检查方法。

适用于 Blender、GLB 或 Three.js 等工作流；具体使用哪些工具取决于项目。纯概念设计或单张图片修饰不需要用这个 skill。

## 安装

以 Codex 为例，将仓库克隆到个人 skills 目录：

```sh
git clone https://github.com/jacl2010/device-3d-replica-skill.git ~/.codex/skills/device-3d-replica
```

如果目标目录已经存在，请先确认其中的内容，避免覆盖。安装后开始一个新会话，在请求中提及 `$device-3d-replica`，并提供设备型号、版本、想看的状态和已有参考资料。例如：

```text
使用 $device-3d-replica 复刻这台相机。先查同版本的实拍和拆机资料，
评估外观和内部结构能还原到什么程度，再整理项目规格并开始建模。
```

## 仓库内容

- [`SKILL.md`](SKILL.md)：调研、规格、建模与验收方法。
- [`references/replica-spec.md`](references/replica-spec.md)：项目规格模板。
- [`scripts/compare_views.py`](scripts/compare_views.py)：生成本地实拍与渲染图对照页的辅助脚本。
- [`agents/openai.yaml`](agents/openai.yaml)：Codex 的技能显示信息。

对照脚本使用 Python 3。先在渲染器中匹配取景，再运行：

```sh
python3 scripts/compare_views.py reference.jpg render.png compare.html
```

在浏览器中打开生成的页面查看全图和叠加效果。脚本不能判断零件的真实结构，也不能代替剖面和运动检查。

## 关于精度

复刻精度取决于能找到的同版本资料、测量数据和实际核验。照片中的估算和缺证部分需要在项目中注明；没有完整测量和公差验证时，不能宣称与实物完全一致。

## License

[MIT](LICENSE)
