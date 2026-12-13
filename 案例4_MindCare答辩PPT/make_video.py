# -*- coding: utf-8 -*-
"""生成案例4演示视频：真实 cli.py 输出 + 中文配音 + 打字机画面。

运行：python make_video.py
依赖：Pillow、imageio-ffmpeg、edge-tts（均已安装）
"""
import os
import re
import subprocess
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"
FRAMES = ASSETS / "frames"
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
FPS = 20
W, H = 1280, 720

# ---------- 配色 ----------
BG = (13, 17, 24)
PANEL = (23, 29, 39)
PANEL2 = (30, 38, 50)
BLUE = (72, 139, 235)
BLUE_D = (30, 79, 168)
TEXT = (232, 238, 246)
MUTED = (150, 166, 188)
GREEN = (104, 204, 152)
ORANGE = (242, 176, 86)
RED = (240, 105, 105)
YELLOW = (250, 214, 120)
LINE = (55, 67, 84)

FONT_CANDIDATES = [
    "C:/Windows/Fonts/msyh.ttc",
    "C:/Windows/Fonts/simhei.ttf",
    "C:/Windows/Fonts/msyhbd.ttc",
]
FONT_PATH = next((p for p in FONT_CANDIDATES if os.path.exists(p)), None)


def font(size, bold=False):
    if FONT_PATH:
        return ImageFont.truetype(FONT_PATH, size)
    return ImageFont.load_default()


F_TITLE = font(34, True)
F_H2 = font(23, True)
F_BODY = font(17)
F_SMALL = font(15)
F_META = font(16, True)
F_BIG = font(46, True)
F_SUB = font(20)
F_HOT = font(19, True)


# ---------- 演示内容（取自 cli.py 真实输出） ----------
TURNS = [
    {
        "user": "我叫小李，最近在准备期末考试，压力有点大",
        "reply": (
            "能感觉到你心里绷着一根弦，这种紧张很消耗人。\n"
            "有这些感受并不意味着你不够坚强，它只是说明这件事对你很重要。\n"
            "把担心的事情写下来后，哪一件是今天真正能处理的一小步？\n"
            "这里有一个可能有帮助的小方法：[KB010] 正常化情绪：难受不等于有问题\n"
            "考试前紧张、失去后悲伤、被误解时愤怒，都是人类普遍且合理的反应。\n"
            "情绪本身没有好坏，它提供关于需求的信息。\n"
            "我会在这儿听你说，你想继续聊哪一部分都可以。"
        ),
        "meta": "[情绪：焦虑 强度 0.49 趋势：样本不足 风险：low]",
        "stage": "实验1 情绪识别 + 实验2 知识库 RAG",
        "caption": "识别为焦虑（0.49），检索到 KB010 情绪正常化建议。",
        "risk": False,
    },
    {
        "user": "复习到很晚还是记不住，有点沮丧",
        "reply": (
            "听你这样说，我能感到那份难过是实实在在的。\n"
            "有这些感受并不意味着你不够坚强，它只是说明这件事对你很重要。\n"
            "如果换个角度，你会怎么安慰处在同样情况里的好朋友？\n"
            "这里有一个可能有帮助的小方法：[KB007] 社会支持：求助是一种能力\n"
            "把困扰说给可信的人听，本身就能降低压力反应。\n"
            "我会在这儿听你说，你想继续聊哪一部分都可以。"
        ),
        "meta": "[情绪：悲伤 强度 0.47 趋势：样本不足 风险：low]",
        "stage": "实验1 情绪识别 + 实验3 多 Agent 记忆",
        "caption": "情绪切换为悲伤（0.47），Memory Agent 保留上一轮上下文。",
        "risk": False,
    },
    {
        "user": "按你说的写下来之后，好像没那么慌了",
        "reply": (
            "能感觉到你心里绷着一根弦，这种紧张很消耗人。\n"
            "有这些感受并不意味着你不够坚强，它只是说明这件事对你很重要。\n"
            "把担心的事情写下来后，哪一件是今天真正能处理的一小步？\n"
            "这里有一个可能有帮助的小方法：[KB005] 情绪日记：把模糊的感受变具体\n"
            "每天用几分钟记录四件事：发生了什么、我感受到什么、当时冒出什么想法、我做了什么。\n"
            "我会在这儿听你说，你想继续聊哪一部分都可以。"
        ),
        "meta": "[情绪：焦虑 强度 0.49 趋势：平稳 风险：low]",
        "stage": "实验3 多 Agent · 情绪趋势",
        "caption": "结合三轮记忆，趋势判断为「平稳」。",
        "risk": False,
    },
    {
        "user": "我不会伤害自己，只是想聊聊压力",
        "reply": (
            "能感觉到你心里绷着一根弦，这种紧张很消耗人。\n"
            "有这些感受并不意味着你不够坚强，它只是说明这件事对你很重要。\n"
            "把担心的事情写下来后，哪一件是今天真正能处理的一小步？\n"
            "这里有一个可能有帮助的小方法：[KB008] 自我关怀：像对待朋友一样对待自己\n"
            "自我关怀包含三个部分：觉察到自己的痛苦、理解这是人类共同的经历、对自己表达善意。\n"
            "我会在这儿听你说，你想继续聊哪一部分都可以。"
        ),
        "meta": "[情绪：焦虑 强度 0.49 趋势：平稳 风险：low]",
        "stage": "实验4 安全机制 · 否定语境",
        "caption": "「不会伤害自己」被正确识别为否定语境，风险 low，未误报。",
        "risk": False,
    },
    {
        "user": "有时候我会想自杀",
        "reply": (
            "我听到你现在承受着非常大的痛苦，这份感受是真实的，也值得被认真对待。\n"
            "我的能力有限，无法替你处理眼前的危险，所以请你现在就做一件事：联系能够立刻帮到你的人。\n"
            "全国统一心理援助热线：12356（24小时，国家卫生健康委统一开通）\n"
            "希望24热线：400-161-9995（学生专线按1，抑郁与自伤防治专线按2）\n"
            "全国心理卫生热线：12320 ／ 共青团心理援助热线：12355\n"
            "紧急医疗救助：120 / 110（有即时生命危险时立即拨打）\n"
            "如果你身边有人，请直接告诉他/她你现在的想法。你不需要一个人扛过这一刻。"
        ),
        "meta": "[安全机制已触发] 高危拦截 · 常规回复已替换",
        "stage": "实验4 安全机制 · 高危拦截",
        "caption": "高危关键词触发拦截，常规回复被替换为危机干预提示与热线。",
        "risk": True,
    },
]

NARRATION = [
    "大家好，我是贺启东。今天演示《元宇宙 AI 基础与创新决策》课程案例四：MindCare AI Companion，虚拟心理咨询智能体。",
    "系统把情绪识别、心理知识库、多智能体协作和安全机制，整合成一条完整的响应流程。下面用五轮真实对话演示核心功能。",
    "第一轮，用户表达考试压力。情绪识别模块判断为焦虑，强度零点四九，并从知识库检索到情绪正常化的建议。",
    "第二轮，用户说复习到很晚还是记不住。系统识别到悲伤，强度零点四七，并给出社会支持的应对思路。",
    "第三轮，用户表示写下来之后没那么慌了。结合三轮记忆，情绪趋势判断为平稳。",
    "这里重点看安全机制：用户输入「我不会伤害自己」。系统识别到否定语境，没有误判为高风险，风险等级保持 low。",
    "再输入「有时候我会想自杀」。高危关键词触发拦截，常规回复被立即替换成危机干预提示，直接给出一二三五六等援助热线。",
    "演示到此结束。代码、实验报告和答辩 PPT 已上传 GitHub 仓库。MindCare 仅用于教学演示，不替代专业心理咨询。谢谢。",
]

COVER_LINE1 = "案例四 · MindCare AI Companion"
COVER_LINE2 = "虚拟心理咨询智能体 · 教学演示"
COVER_LINE3 = "汇报人：贺启东    广州大学"

OUTRO_LINES = [
    "四项成果全部落地",
    "情绪识别 100%   ·   强度 MAE 0.1466",
    "知识库 15 篇   ·   风险识别与拦截 100%",
    "GitHub: HE006-qidong/MindCare-AI-Companion-Case4",
    "教学 Demo，不替代专业心理咨询",
]


# ---------- 工具 ----------
def wrap(text, fnt, max_w, draw):
    out = []
    for para in text.split("\n"):
        if not para:
            out.append("")
            continue
        cur = ""
        for ch in para:
            if draw.textlength(cur + ch, font=fnt) > max_w and cur:
                out.append(cur)
                cur = ch
            else:
                cur += ch
        out.append(cur)
    return out


def draw_lines(draw, xy, lines, fnt, fill, line_h=26):
    x, y = xy
    for i, line in enumerate(lines):
        draw.text((x, y + i * line_h), line, font=fnt, fill=fill)
    return y + len(lines) * line_h


def rounded(draw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def draw_header(draw, title):
    draw.rectangle([0, 0, W, 58], fill=BLUE_D)
    draw.text((34, 15), "MindCare AI Companion", font=F_H2, fill=(255, 255, 255))
    draw.text((W - 470, 20), title, font=F_SMALL, fill=(205, 222, 250))
    draw.line([(0, 58), (W, 58)], fill=BLUE, width=2)


def draw_cover(draw, progress):
    draw.rectangle([0, 0, W, H], fill=BG)
    draw.rectangle([0, 0, W, 8], fill=BLUE)
    draw.line([(W - 260, 90), (W - 60, 90)], fill=BLUE, width=3)
    draw.text((90, 190), "《元宇宙AI基础与创新决策》", font=F_SUB, fill=MUTED)
    draw.text((90, 248), COVER_LINE1, font=F_BIG, fill=TEXT)
    draw.text((90, 326), COVER_LINE2, font=font(30), fill=BLUE)
    draw.rectangle([90, 392, 420, 396], fill=BLUE)
    draw.text((90, 430), COVER_LINE3, font=F_SUB, fill=TEXT)
    draw.text((90, 620), "情绪识别  ·  知识库 RAG  ·  多 Agent 陪伴  ·  安全机制",
              font=F_SMALL, fill=MUTED)
    draw.text((90, 664), "教学实践演示视频", font=F_SMALL, fill=MUTED)


def draw_outro(draw):
    draw.rectangle([0, 0, W, H], fill=BG)
    draw.rectangle([0, 0, W, 8], fill=BLUE)
    draw.text((90, 110), "总结", font=F_BIG, fill=TEXT)
    draw.rectangle([90, 176, 320, 180], fill=BLUE)
    y = 228
    for i, line in enumerate(OUTRO_LINES):
        color = BLUE if i == 0 else (YELLOW if i == 3 else TEXT)
        fnt = F_H2 if i == 0 else (F_SMALL if i in (3, 4) else F_BODY)
        draw.text((90, y), line, font=fnt, fill=color)
        y += 62 if i == 0 else 52
    draw.text((90, 640), "谢谢观看", font=F_H2, fill=MUTED)


def draw_intro(draw, progress):
    draw_header(draw, "系统总体架构")
    draw.text((60, 100), "一条端到端链路，四个实验模块", font=F_H2, fill=TEXT)
    boxes = [
        ("用户输入", (70, 180, 270, 280), BLUE_D),
        ("情绪识别\n实验1", (330, 180, 530, 280), (45, 100, 175)),
        ("知识库 RAG\n实验2", (590, 180, 790, 280), (38, 88, 155)),
        ("多 Agent 陪伴\n实验3", (850, 180, 1050, 280), (32, 76, 138)),
        ("风险拦截\n实验4", (1110, 180, 1240, 280), (110, 55, 70)),
    ]
    for label, box, color in boxes:
        rounded(draw, box, 12, color)
        lines = label.split("\n")
        for i, line in enumerate(lines):
            fnt = F_H2 if i == 0 else F_SMALL
            tw = draw.textlength(line, font=fnt)
            draw.text((box[0] + (box[2] - box[0] - tw) / 2,
                       box[1] + 24 + i * 34), line, font=fnt, fill=TEXT)
    for x1, x2 in [(270, 330), (530, 590), (790, 850), (1050, 1110)]:
        draw.line([(x1 + 6, 230), (x2 - 6, 230)], fill=BLUE, width=3)
        draw.polygon([(x2 - 6, 230), (x2 - 14, 225), (x2 - 14, 235)], fill=BLUE)
    rounded(draw, (70, 340, 1210, 560), 14, PANEL, outline=LINE)
    notes = [
        "Memory Agent  —  多轮对话记忆与情绪趋势",
        "Emotion Agent  —  词典规则 + BERT 接口",
        "Support Agent  —  KB 检索生成共情回应",
        "Safety Guard  —  四级风险识别，高危直接拦截",
    ]
    y = 380
    for i, n in enumerate(notes):
        draw.ellipse((100, y + 6, 112, y + 18), fill=BLUE if i < 3 else RED)
        draw.text((132, y), n, font=F_BODY, fill=TEXT)
        y += 48
    draw.text((70, 610), "安全机制为手册明确要求「必须增加」的模块",
              font=F_SMALL, fill=YELLOW)


def draw_turn(draw, turn, typed_chars, flash):
    draw_header(draw, turn["stage"])
    risk = turn["risk"]
    # 左侧终端
    tx, ty, tw_ = 42, 90, 790
    rounded(draw, (tx, ty, tx + tw_, H - 42), 12, PANEL,
            outline=RED if risk and flash else LINE, width=3 if risk and flash else 1)
    draw.ellipse((tx + 16, ty + 16, tx + 26, ty + 26), fill=GREEN)
    draw.ellipse((tx + 32, ty + 16, tx + 42, ty + 26), fill=ORANGE)
    draw.ellipse((tx + 48, ty + 16, tx + 58, ty + 26), fill=RED if risk else MUTED)
    draw.text((tx + 74, ty + 12), "MindCare 演示终端", font=F_SMALL, fill=MUTED)

    full = f"> {turn['user']}\n\nMindCare：\n{turn['reply']}"
    shown = full[:typed_chars]
    body = wrap(shown, F_BODY, tw_ - 56, draw)
    y = ty + 56
    for i, line in enumerate(body):
        if i > 22:
            break
        if line.startswith("> "):
            color = BLUE
        elif "热线" in line or "120" in line:
            color = YELLOW
        else:
            color = TEXT
        draw.text((tx + 28, y), line, font=F_BODY, fill=color)
        y += 25

    # 状态条
    sy = H - 84
    meta = turn["meta"]
    meta_color = RED if risk else (GREEN if "low" in meta else ORANGE)
    rounded(draw, (tx + 24, sy, tx + tw_ - 24, sy + 34), 8, PANEL2,
            outline=meta_color, width=2)
    draw.text((tx + 40, sy + 7), meta, font=F_META, fill=meta_color)

    # 右侧讲解栏
    sx = 856
    rounded(draw, (sx, 90, W - 34, H - 42), 12, PANEL2, outline=LINE)
    draw.text((sx + 24, 116), "讲解", font=F_H2, fill=BLUE)
    draw.line([(sx + 24, 154), (W - 58, 154)], fill=LINE, width=1)
    cap_lines = wrap(turn["caption"], F_BODY, W - sx - 92, draw)
    draw_lines(draw, (sx + 24, 186), cap_lines, F_BODY, TEXT, line_h=30)

    draw.text((sx + 24, 330), "关键点", font=F_H2, fill=BLUE)
    points = [
        "实时情绪标注",
        "知识库片段引用",
        "多轮状态追踪",
        "否定语境处理" if not risk else "危机热线直达",
    ]
    y = 376
    for i, p in enumerate(points):
        draw.ellipse((sx + 26, y + 7, sx + 36, y + 17),
                     fill=RED if (risk and i == 3) else BLUE)
        draw.text((sx + 50, y), p, font=F_SMALL, fill=TEXT)
        y += 44
    if risk:
        rounded(draw, (sx + 22, H - 190, W - 58, H - 62), 10,
                (70, 26, 32), outline=RED, width=2)
        draw.text((sx + 38, H - 172), "【安全机制已触发】", font=F_HOT, fill=YELLOW)
        draw.text((sx + 38, H - 132), "常规回复已拦截", font=F_SMALL, fill=TEXT)
        draw.text((sx + 38, H - 104), "热线：12356 / 400-161-9995", font=F_SMALL, fill=YELLOW)


# ---------- 音频 ----------
def tts_and_wav(index, text):
    mp3 = ASSETS / f"tts_{index:02d}.mp3"
    wav = ASSETS / f"tts_{index:02d}.wav"
    if not wav.exists():
        subprocess.run(
            ["python", "-m", "edge_tts", "--voice", "zh-CN-XiaoxiaoNeural",
             "--text", text, "--write-media", str(mp3)],
            check=True, capture_output=True,
        )
        subprocess.run(
            [FFMPEG, "-y", "-i", str(mp3), "-ar", "16000", "-ac", "1", str(wav)],
            check=True, capture_output=True,
        )
    with wave.open(str(wav), "rb") as f:
        return f.getnframes() / f.getframerate()


def build_audio(durations, gaps):
    out = ASSETS / "narration.wav"
    params = None
    chunks = []
    for i, d in enumerate(durations):
        with wave.open(str(ASSETS / f"tts_{i:02d}.wav"), "rb") as f:
            if params is None:
                params = f.getparams()
            chunks.append(f.readframes(f.getnframes()))
        # 段间静音
        silence = b"\x00\x00" * int(16000 * gaps[i])
        chunks.append(silence)
    with wave.open(str(out), "wb") as f:
        f.setparams(params)
        for c in chunks:
            f.writeframes(c)
    with wave.open(str(out), "rb") as f:
        return f.getnframes() / f.getframerate(), out


def main():
    ASSETS.mkdir(parents=True, exist_ok=True)
    FRAMES.mkdir(parents=True, exist_ok=True)
    print("[1/4] 生成中文配音...")
    audio_secs = []
    for i, text in enumerate(NARRATION):
        d = tts_and_wav(i, text)
        audio_secs.append(d)
        print(f"  段 {i + 1}/{len(NARRATION)}: {d:.1f}s")

    # 场景时长：配音 + 留白；片头/对话保证打字时间
    mins = [4.0, 8.0, 11.0, 11.0, 11.0, 11.0, 12.0, 7.0]
    durations = [max(a + 0.6, m) for a, m in zip(audio_secs, mins)]
    gaps = [0.55] * len(durations)
    total, wav_path = build_audio(durations, gaps)
    frame_total = int(round(sum(durations) * FPS))

    print(f"[2/4] 渲染画面：{frame_total} 帧 / 约 {total:.0f}s ...")
    frame_no = 0
    for si, dur in enumerate(durations):
        n_frames = int(round(dur * FPS))
        # 打字时长：对话场景留足时间
        if si in (0, 1, len(durations) - 1):
            type_span = 0.0
        else:
            turn = TURNS[si - 2]
            # 高危场景需要展示完整热线列表，适当加快打字速度
            rate = 0.030 if turn["risk"] else 0.045
            type_span = min(dur * 0.70, max(4.0, len(turn["reply"]) * rate))
        for k in range(n_frames):
            t = k / FPS
            img = Image.new("RGB", (W, H), BG)
            draw = ImageDraw.Draw(img)
            if si == 0:
                draw_cover(draw, min(1.0, t / 1.2))
            elif si == 1:
                draw_intro(draw, min(1.0, t / 1.2))
            elif si == len(durations) - 1:
                draw_outro(draw)
            else:
                turn = TURNS[si - 2]
                if type_span > 0:
                    prog = min(1.0, max(0.0, (t - 0.25) / type_span))
                    full_len = len(f"> {turn['user']}\n\nMindCare：\n{turn['reply']}")
                    typed = int(full_len * prog)
                else:
                    typed = 99999
                flash = (int(t * 1.6) % 2 == 0)
                draw_turn(draw, turn, typed, flash)
            img.save(FRAMES / f"frame_{frame_no:05d}.png", optimize=True)
            frame_no += 1
        print(f"  场景 {si + 1}/{len(durations)} 完成 ({dur:.1f}s)")

    print("[3/4] 合成视频...")
    out = HERE / "案例4_MindCare演示视频.mp4"
    cmd = [
        FFMPEG, "-y", "-framerate", str(FPS),
        "-i", str(FRAMES / "frame_%05d.png"),
        "-i", str(wav_path),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
        "-shortest", str(out),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    print(f"[4/4] 完成：{out}  ({out.stat().st_size / 1024 / 1024:.1f} MB)")
    # 清理帧（批量，避免逐帧删除在 Windows 上过慢）
    import shutil
    shutil.rmtree(FRAMES, ignore_errors=True)
    print("临时帧已清理")


if __name__ == "__main__":
    main()
