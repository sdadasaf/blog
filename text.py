import os
import json
import math
import time
import subprocess  # ⬅️ 新增导入

# 原有导入保持不变
from moviepy.video.io.VideoFileClip import VideoFileClip
from PIL import Image as PILImage

from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.media import Image
from agno.knowledge.reader.pdf_reader import PDFReader

# ================= ⚙️ 配置区域 =================
BASE_DIR = "test_zone"
PDF_FILENAME = "【资料】基期量（第三节）【公众号：鹦鹉资料库】.pdf"
VIDEO_FILENAME = "03.【资料】基期量.mp4"

# 🔑 API 配置（保持不变）
EPHONE_API_KEY = "sk-vakH4awfFSF4BrS8c8Ujqc0zqDKI7GdGUYcj2P973GKx9nv2"
EPHONE_BASE_URL = "https://api.ephone.ai/v1"
MODEL_NAME = "qwen3-max-preview"

# 切割参数
CHUNK_DURATION = 1200  # 20分钟
OVERLAP = 60  # 1分钟重叠
FRAME_INTERVAL = 10  # 每10秒截一张图

# 路径
PDF_PATH = os.path.join(BASE_DIR, "pdfs", PDF_FILENAME)
VIDEO_PATH = os.path.join(BASE_DIR, "videos", VIDEO_FILENAME)
CHUNK_DIR = os.path.join(BASE_DIR, "chunks")
RESULT_DIR = os.path.join(BASE_DIR, "results")


# ================= 🛠️ 核心功能函数 =================

def split_video_safe(input_path, output_dir):
    """
    🚀 最稳定版切割：直接调用系统 ffmpeg（无损、极速、不依赖 moviepy 参数）
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # 获取视频总时长
    try:
        temp_clip = VideoFileClip(input_path)
        total_duration = temp_clip.duration
        temp_clip.close()
    except Exception as e:
        print(f"❌ 无法读取视频文件: {e}")
        return []

    step = CHUNK_DURATION - OVERLAP
    num_chunks = math.ceil((total_duration - OVERLAP) / step)
    chunks = []

    print(f"🎬 视频总长: {total_duration / 60:.1f} 分钟")
    print(f"⚡️ 启动 ffmpeg 无损切割模式 (预计 {num_chunks} 段，几秒到几十秒完成)...")

    for i in range(num_chunks):
        start = i * step
        end = min(start + CHUNK_DURATION, total_duration)

        filename = f"chunk_{i + 1:02d}_{int(start)}_{int(end)}.mp4"
        out_path = os.path.join(output_dir, filename)
        chunks.append(out_path)

        if os.path.exists(out_path):
            print(f"   ⏩ 第 {i + 1} 段已存在，跳过。")
            continue

        print(f"   ✂️ 切割第 {i + 1} 段: {start / 60:.1f}m - {end / 60:.1f}m")

        # ⬇️ 核心：直接调用 ffmpeg，无损复制流
        cmd = [
            'ffmpeg', '-y',                  # -y 自动覆盖
            '-i', input_path,
            '-ss', str(start),               # 起始时间
            '-to', str(end),                 # 结束时间
            '-avoid_negative_ts', 'make_zero',
            '-c', 'copy',                    # 无损复制，不重新编码
            '-map', '0',                     # 复制所有流（视频+音频+字幕）
            out_path
        ]

        try:
            result = subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print(f"   ✅ 第 {i + 1} 段切割成功")
        except subprocess.CalledProcessError as e:
            print(f"   ❌ 切割失败（ffmpeg 返回错误）: {e}")
        except FileNotFoundError:
            print("   ❌ 未找到 ffmpeg 可执行文件！请确保已安装 ffmpeg 并加入系统 PATH")
            print("       下载地址: https://www.gyan.dev/ffmpeg/builds/")
            return []

    print("✅ 所有视频段切割完成！")
    return chunks


# 其余函数完全不变（extract_frames_from_chunk、read_pdf、校验函数等）
def extract_frames_from_chunk(video_path, interval=10):
    """从视频切片中提取图片帧 (用于发给 AI 看)"""
    print(f"   🖼️ 正在抽帧 (每 {interval} 秒)...")
    try:
        clip = VideoFileClip(video_path)
        duration = clip.duration
        frames = []

        for t in range(0, int(duration), interval):
            frame_matrix = clip.get_frame(t)
            temp_img_path = video_path.replace(".mp4", f"_frame_{t}.jpg")
            img = PILImage.fromarray(frame_matrix)
            img.save(temp_img_path, format="JPEG", quality=70)
            frames.append(temp_img_path)

        clip.close()
        return frames
    except Exception as e:
        print(f"   ⚠️ 抽帧失败: {e}")
        return []


def read_pdf(path):
    print(f"📄 读取讲义: {path}")
    if not os.path.exists(path):
        print("❌ 讲义文件不存在！")
        return ""
    reader = PDFReader()
    docs = reader.read(path)
    return "\n".join([d.content for d in docs])


def check_physical_integrity(chunks, total_duration_sec):
    if not chunks: return
    last_chunk = sorted(chunks)[-1]
    try:
        end_time = int(last_chunk.split("_")[-1].replace(".mp4", ""))
        diff = abs(total_duration_sec - end_time)
        if diff < 10:
            print(f"✅ [校验通过] 视频覆盖时长匹配 ({end_time}s / {total_duration_sec:.0f}s)")
        else:
            print(f"⚠️ [校验警告] 时长可能有偏差，请人工确认最后一分钟内容。")
    except:
        pass


def check_content_integrity(results_dir, expected_count):
    print("\n🔍 最终内容完整性检查...")
    actual_files = [f for f in os.listdir(results_dir) if f.startswith("result_") and f.endswith(".json")]
    if len(actual_files) == expected_count:
        print(f"✅ [校验通过] 所有 {expected_count} 个分段均已生成结果文件。")
    else:
        print(f"❌ [校验失败] 预期 {expected_count} 个文件，实际找到 {len(actual_files)} 个。请检查报错日志。")


# ================= 🚀 主程序 =================

def main():
    if not os.path.exists(RESULT_DIR): os.makedirs(RESULT_DIR)
    if not os.path.exists(CHUNK_DIR): os.makedirs(CHUNK_DIR)

    handout_text = read_pdf(PDF_PATH)
    print(f"📚 讲义长度: {len(handout_text)} 字符")

    try:
        temp = VideoFileClip(VIDEO_PATH)
        duration = temp.duration
        temp.close()
    except:
        duration = 0

    video_chunks = split_video_safe(VIDEO_PATH, CHUNK_DIR)
    check_physical_integrity(video_chunks, duration)

    agent = Agent(
        model=OpenAIChat(
            id=MODEL_NAME,
            api_key=EPHONE_API_KEY,
            base_url=EPHONE_BASE_URL
        ),
        description="公考课程分析师",
        instructions=f"""
        你拥有本节课的【讲义文本】：
        <handout>{handout_text[:15000]}</handout> (注：文本已截取前1.5万字)

        你将收到一组**视频截图**，这代表了一段课程视频的内容。

        请结合【截图中的板书】和【讲义文本】：
        1. 识别截图里老师正在讲哪道题。
        2. 在讲义中找到对应的标准题干和选项。
        3. 提取老师在板书上写的解题步骤或笔记。

        请仅输出 JSON 格式。
        """,
        markdown=True
    )

    for i, chunk_path in enumerate(video_chunks):
        result_file = os.path.join(RESULT_DIR, f"result_{i + 1:02d}.json")
        if os.path.exists(result_file):
            print(f"⏩ 第 {i + 1} 段已完成，跳过。")
            continue

        print(f"\n🤖 正在处理第 {i + 1}/{len(video_chunks)} 段...")

        frames = extract_frames_from_chunk(chunk_path, interval=FRAME_INTERVAL)
        print(f"   👁️ 生成了 {len(frames)} 张视觉采样图")

        if not frames:
            print("   ⚠️ 警告：未提取到图片，跳过此段。")
            continue

        try:
            agno_images = [Image(filepath=fp) for fp in frames]
            response = agent.run(
                f"这是视频第 {i + 1} 部分的截图序列（每 {FRAME_INTERVAL} 秒一张）。请分析内容。",
                images=agno_images
            )
            with open(result_file, 'w', encoding='utf-8') as f:
                f.write(response.content)
            print(f"   ✅ 第 {i + 1} 段提取成功！")

        except Exception as e:
            print(f"   ❌ API 调用失败: {e}")

        # 清理临时图片
        for fp in frames:
            try:
                os.remove(fp)
            except:
                pass

    check_content_integrity(RESULT_DIR, len(video_chunks))


if __name__ == "__main__":
    main()