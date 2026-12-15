# 大学生采访 · AI 视频包装流水线

**把一段采访口播，自动做成带数字、图表、卡片墙和解说的讲解型视频。**

[English](README.md) · 中文

[![License: MIT](https://img.shields.io/badge/License-MIT-2ea44f.svg)](LICENSE)
[![Node](https://img.shields.io/badge/Node-%3E%3D18-339933.svg)](https://nodejs.org)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg)](https://www.python.org)
[![Remotion](https://img.shields.io/badge/Remotion-4.0.242-0B84FF.svg)](https://www.remotion.dev)

![演示：这条流水线渲染出的 30 秒讲解片](docs/assets/demo.gif)

> 上面的演示由本仓库直接渲染：**虚构脚本**，7 个场景，739 帧，1920×1080 @ 24fps，30.81 秒。

## 它解决什么问题

普通字幕工具只会在人脸上叠一行字。讲解型视频要的是：说到「两百块」的瞬间弹出大数字，
说到「多一份生活费」时柱状图长出来，人物介绍时三张卡片依次点亮，转场和音效都卡在话音上。

这套流水线把这件事变成可复现的几步：

~~~text
采访原声 ──▶ faster-whisper 转写 ──▶ 断句 / 切片 ──▶ timeline.json
                                                        │
                                                  scenes.py（Python 分镜）
                                                        │
                                                        ▼
                                       Remotion  ◀── shots.json + sfx.json + keyframes.json
                                          │
                                          ▼
                                  1080p / 24fps 讲解视频
~~~

## 特性

- **8 步纯本地命令行流程**：转写、长段二次转写、合并成句、切成 14–26 字口播单元、选段、
  生成时间轴、编译分镜、渲染。除转写外只用 Python 标准库，不需要任何 API Key。
- **分镜用 Python 写**：<code>G('S03').k('两百')</code> 直接返回「两百」被说出的那一秒，
  数字、图表、摄像机都卡在关键词上。
- **Remotion 组件库**：巨型数字、横向/纵向柱图、卡片墙、对比面板、流程图、树状图、饼图、
  时间轴、画中画人物镜头、3D 飞入和 8 种转场。
- **7 套整体画风**：财经剪纸、报刊纸本、复古终端、纸币雕版、档案证据墙、黑板粉笔、像素关卡。
- **确定性编译**：<code>story_core.py</code> 把时间轴和分镜编译成唯一的 <code>shots.json</code>，
  渲染阶段不猜时间。
- **开箱即跑的演示**：仓库自带 OFL 开源字体、主题底图和合成的占位视频，克隆后一条命令出片。
- **隐私优先**：仓库与历史里没有真实受访者的音视频、逐字稿和真实分镜；演示脚本是虚构的。

## 演示

| 片名卡 | 人物卡片墙 |
|---|---|
| ![片名](docs/assets/01-title.jpg) | ![人物卡](docs/assets/02-profile-wall.jpg) |
| **动态图表** | **要点卡片** |
| ![柱状图](docs/assets/03-income-chart.jpg) | ![要点](docs/assets/04-takeaways.jpg) |

完整 30 秒成片见 [v1.0.0 Release](https://github.com/8-321/dxs-interview-pipeline/releases/tag/v1.0.0)。

仓库只内置了财经主题的底图；其余六套画风的纹理可用
<code>node scripts/fetch-upstream-assets.mjs</code> 从上游 MIT 仓库拉取。

## 快速开始

需要 Node 18+、Python 3.10+、npm；渲染还需要 PATH 里有 ffmpeg（首次渲染会自动下载
Remotion 的无头 Chrome）。

~~~bash
git clone https://github.com/8-321/dxs-interview-pipeline.git
cd dxs-interview-pipeline/remotion
npm install

npm run story     # 编译演示分镜    -> src/data/shots.json
npm run stills    # 抽 7 张检查帧  -> out/stills/f_*.png
npm run video     # 渲染完整演示片  -> out/demo.mp4
~~~

Windows 上如果 <code>python</code> 弹出微软商店，说明是空壳；把 <code>python</code> 换成真实解释器路径，
或直接运行 <code>python story_core.py ../sample/timeline.demo.json ../sample/scenes_demo.py</code>。

干净环境下演示的预期数字：

| 步骤 | 产物 | 大小 |
|---|---|---|
| <code>npm run story</code> | 739 帧 / 30.81 秒 / 7 场景 / 12 条字幕 / 9 个音效点 | <code>shots.json</code> |
| <code>npm run stills</code> | 7 张 1920×1080 PNG | 每张约 3 MB |
| <code>npm run video</code> | 1920×1080、24fps、H.264 | 约 28 MB |

## 分镜 30 秒上手

时间轴是一串片段，带起止时间、口播原文和字幕：

~~~json
{"id": "S03", "kind": "clip", "src": "clips/source.mp4", "tin": 8.45, "tout": 11.68,
 "say": "启动成本其实不到两百块", "sub": "启动成本其实不到两百块"}
~~~

分镜是普通 Python，每个元素写相对于关键词的时间：

~~~python
def cost():
    A = G('S03')                         # 拿到 S03 这一段
    t0, t1 = A.t0, A.t1
    sc = Scene('cost', t0, {'type': 'dark', 'v': 3, 'particles': True})
    sc.cam(t0, x=930, y=500, s=1.12)     # 摄像机关键帧
    sc.add('bignum', t0 + 0.02, v='200', unit='块', kicker='启动成本',
           count=[0, 200, 0], anim='zoom', sfx='kaching')
    sc.add('tag', t0 + 0.5, txt='≈ 一顿饭钱', x=1430, y=300, size=44)
    show(sc, t0, t1)
~~~

编译与渲染：

~~~bash
python story_core.py timeline.json scenes.py   # -> shots.json / sfx.json / keyframes.json
node render.mjs stills out/stills 53 176        # 抽帧自查
node render.mjs video out/video.mp4 * * 6       # 全片，6 并发
~~~

完整示例见 [sample/scenes_demo.py](sample/scenes_demo.py)，字段和辅助函数见
[docs/01-流程.md](docs/01-流程.md)。

## 换成你自己的采访

~~~bash
# 1. 把处理干净的人声放到 work/source.wav，然后转写
python pipeline/transcribe.py --audio work/source.wav --out work/raw_segments.json
python pipeline/refine_long.py --audio work/source.wav --segments work/raw_segments.json --out work/refined_segments.json

# 2. 切成 14–26 字的口播单元，导出可读文本方便通读
python pipeline/build_units.py --in work/refined_segments.json --out work/units.json --txt work/units.txt

# 3. 按 select.json 选段，生成时间轴并补上片名卡、片尾卡
python pipeline/build_timeline.py --units work/units.json --select work/select.json --out work/timeline_clips.json
python pipeline/finalize_timeline.py --in work/timeline_clips.json --out work/timeline.json
~~~

然后写自己的分镜，在 <code>remotion/</code> 里编译：

~~~bash
python story_core.py ../work/timeline.json ./scenes.py
~~~

把出镜视频放到 <code>remotion/public/clips/source.mp4</code>，选段表里的 <code>src</code>
填 <code>clips/source.mp4</code> 即可。全流程本地运行，不上传任何素材。

## 仓库结构

| 路径 | 内容 |
|---|---|
| <code>pipeline/</code> | 转写、长段重切、合并成句、切片、选段、时间轴 |
| <code>remotion/story_core.py</code> | 分镜编译器（时间轴 + 分镜 → <code>shots.json</code>） |
| <code>remotion/src/</code> | Remotion 合成入口、7 套画风、组件库 |
| <code>remotion/render.mjs</code> | 抽帧与渲染命令，自动裁剪帧范围 |
| <code>sample/</code> | 虚构示例数据，演示和测试都用它 |
| <code>remotion/public/</code> | OFL 字体、主题底图、合成占位视频 |
| <code>tests/</code> | 流水线与编译器集成测试 |
| <code>docs/</code> | 流程说明、隐私与版权清单、截图 |

## 测试

~~~bash
python -m unittest discover -s tests -v
~~~

测试会在临时目录里从零编译演示分镜，校验总时长、帧数、场景是否连续覆盖、字幕与音效输出，
并检查示例文件里没有本地路径和个人标识。

## 隐私

仓库源自一次真实采访项目，但只保留了方法和虚构示例：原声、视频、逐字稿、真实分镜、成片
都不在仓库和提交历史里。要发布真实项目的衍生仓库，先读
[docs/02-隐私与版权.md](docs/02-隐私与版权.md)——里面有排除清单、泄漏扫描命令和误传后的处理步骤。

## 路线图

- [ ] <code>npx interview-explainer new</code> 一键建项目
- [ ] 从逐字稿自动找爆点、建议段落节奏
- [ ] 浏览器时间轴编辑器，实时预览 Remotion 合成
- [ ] 一条命令混音（人声标准化 + 音乐闪避 + 音效）
- [ ] 更多语言预设与 9:16 竖屏版式

欢迎提 Issue 和 PR，见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 许可证

MIT。分镜引擎与组件库改编自 [howoneai/xiaolin-explainer-packaging](https://github.com/howoneai/xiaolin-explainer-packaging)（MIT）；
仓库内字体为 SIL OFL 1.1。详见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) 和 [LICENSE](LICENSE)。

如果这个项目帮你省了一个周末的剪辑时间，点个 ⭐ 让更多创作者看到它。
