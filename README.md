# extract-video-ppt（增强版）

从视频中自动提取 PPT 幻灯片，支持 AI 超分辨率高清增强，输出高质量 PDF。

本项目基于 [wudududu/extract-video-ppt](https://github.com/wudududu/extract-video-ppt) 修改，在原版基础上修复了若干 Bug，并新增了 AI 超分辨率功能和独立的 PDF 高清修复脚本。

---

## 相比原版的改动

| 类别 | 说明 |
|------|------|
| Bug 修复 | 修复 `fpdf2` 新版 API 不兼容导致无法生成 PDF 的问题 |
| 画质修复 | 修复 PDF 页面尺寸单位错误（原来约 25 DPI，修正为正确的 72 DPI） |
| 画质提升 | 截图保存 JPEG 质量从默认值提升至 100 |
| 新功能 | 新增 `--upscale` 参数，使用 AI 超分辨率对每帧做 4x 放大（EDSR / LapSRN / ESPCN 模型可选） |
| 体验提升 | 进度显示改为逐行追加，实时显示百分比和已保存帧数，不再用清屏覆盖 |
| 新脚本 | 新增 `enhance_pdf.py`，对已生成的 PDF 使用 Real-ESRGAN 做 AI 高清修复，效果最佳 |

---

## 环境要求

- Python 3.8+
- Windows / macOS / Linux

---

## 安装

```bash
git clone https://github.com/LIYIKANG/extract-video-ppt.git
cd extract-video-ppt
pip install -e .
```

依赖项会自动安装：`click`、`fpdf2`、`matplotlib`、`opencv-contrib-python`、`numpy`

> 注意：需要安装 `opencv-contrib-python` 而不是 `opencv-python`，二者不能共存，安装前请先卸载旧版：
> ```bash
> pip uninstall opencv-python
> pip install opencv-contrib-python
> ```

---

## 基本用法

```bash
evp [选项] <输出目录> <视频文件路径>
```

### 参数说明

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--similarity` | 帧相似度阈值，低于此值才保存（越大提取越多帧） | `0.6` |
| `--pdfname` | 输出 PDF 文件名 | `output.pdf` |
| `--start_frame` | 开始时间点，格式 `HH:MM:SS` | `00:00:00` |
| `--end_frame` | 结束时间点，格式 `HH:MM:SS` | 视频末尾 |
| `--upscale` | 启用 AI 超分辨率（4x，首次使用自动下载模型约 30-150 MB） | 关闭 |
| `--upscale_model` | 超分模型：`espcn`（快）/ `lapsrn`（均衡）/ `edsr`（最佳但慢） | `edsr` |

### 示例

**普通提取：**
```bash
evp --similarity 0.6 --pdfname slides.pdf ./output my_video.mp4
```

**开启 AI 超分辨率（推荐 espcn，速度快）：**
```bash
evp --similarity 0.6 --pdfname slides_hd.pdf --upscale --upscale_model espcn ./output my_video.mp4
```

---

## PDF 高清修复（Real-ESRGAN）

对已生成的 PDF 进行 AI 高清修复，使用 Real-ESRGAN x4plus 模型，生成细节最好。

### 步骤

**1. 下载 Real-ESRGAN 独立程序**（无需安装，有 GPU 自动加速，无 GPU 也可用）

前往 [Real-ESRGAN Releases](https://github.com/xinntao/Real-ESRGAN/releases/tag/v0.2.5.0)，下载对应平台的压缩包：

| 平台 | 文件名 |
|------|--------|
| Windows | `realesrgan-ncnn-vulkan-20220424-windows.zip` |
| Linux | `realesrgan-ncnn-vulkan-20220424-ubuntu.zip` |
| macOS | `realesrgan-ncnn-vulkan-20220424-macos.zip` |

解压到任意目录，例如 `C:\realesrgan`。

**2. 安装 Python 依赖**

```bash
pip install pymupdf pillow fpdf2
```

**3. 修改 `enhance_pdf.py` 顶部的路径配置**

```python
INPUT_PDF  = r"待处理的PDF路径\slides.pdf"
OUTPUT_PDF = r"输出路径\slides_realesrgan.pdf"
ESRGAN_EXE = r"C:\realesrgan\realesrgan-ncnn-vulkan.exe"
WORK_DIR   = r"临时工作目录（建议放在剩余空间 > 3 GB 的盘）"
```

**4. 运行**

```bash
python enhance_pdf.py
```

> **磁盘空间提示：** 每张 4x 增强后的 PNG 约 30 MB，81 页视频约需 2.5 GB 临时空间。最终输出 PDF 使用 JPEG(92) 压缩，约 60-80 MB。

---

## 效果对比

| 版本 | 分辨率（示例视频 960×720） | 文件大小 |
|------|--------------------------|----------|
| 原版 | 960×720，约 25 DPI | ~7 MB |
| 本版（修复 DPI） | 960×720，72 DPI | ~12 MB |
| `--upscale espcn` | 3840×2880（4x AI 放大） | ~130 MB |
| Real-ESRGAN 修复版 | 3840×2880（AI 生成细节） | ~60 MB |

---

## 原项目

本项目基于 [wudududu/extract-video-ppt](https://github.com/wudududu/extract-video-ppt)（MIT License）修改。
