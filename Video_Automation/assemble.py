#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
assemble.py — يجمع الصور والصوت في فيديو واحد، ويحرق الترجمة لو موجودة.

المتطلبات: FFmpeg مثبت (أمر ffmpeg لازم يشتغل في الترمينال).

أمثلة:
    python assemble.py --images images --audio voice.wav --out final.mp4
    python assemble.py --images images --audio voice.wav --subs voice.srt --out final.mp4
    python assemble.py --images images --audio voice.wav --seconds 5 --out final.mp4

فولدر الصور لازم يكون فيه صور بأسماء مرتبة: 01.png, 02.png, ...
"""

import argparse
import pathlib
import shutil
import subprocess
import sys
import tempfile

IMG_EXT = (".png", ".jpg", ".jpeg", ".webp")


def collect_images(folder: pathlib.Path) -> list:
    """يرجع الصور مرتبة بالاسم."""
    if not folder.is_dir():
        sys.exit("فولدر الصور مش موجود: " + str(folder))
    images = sorted(p for p in folder.iterdir() if p.suffix.lower() in IMG_EXT)
    if not images:
        sys.exit("مفيش صور في: " + str(folder))
    return images


def build_concat_file(images, seconds: float, target: pathlib.Path) -> None:
    """يعمل ملف list.txt اللي FFmpeg بيقرا منه ترتيب الصور ومدتها."""
    lines = []
    for img in images:
        lines.append("file '" + img.resolve().as_posix() + "'")
        lines.append("duration " + str(seconds))
    # آخر صورة بتتكرر عشان FFmpeg يقراها صح
    lines.append("file '" + images[-1].resolve().as_posix() + "'")
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="تجميع الصور والصوت في فيديو")
    parser.add_argument("--images", required=True, help="فولدر الصور")
    parser.add_argument("--audio", required=True, help="ملف الصوت (wav أو mp3)")
    parser.add_argument("--subs", default="", help="ملف الترجمة .srt (اختياري)")
    parser.add_argument("--out", default="final.mp4", help="ملف الفيديو الناتج")
    parser.add_argument("--seconds", type=float, default=4.0, help="مدة كل صورة بالثواني")
    parser.add_argument("--size", default="1080:1920", help="مقاس الفيديو")
    args = parser.parse_args()

    if shutil.which("ffmpeg") is None:
        sys.exit("FFmpeg مش مثبت. نزّله من ffmpeg.org وحطه في PATH.")

    audio = pathlib.Path(args.audio)
    if not audio.exists():
        sys.exit("ملف الصوت مش موجود: " + str(audio))

    images = collect_images(pathlib.Path(args.images))
    print("لقيت " + str(len(images)) + " صورة، وكل واحدة " + str(args.seconds) + " ثانية.")

    with tempfile.TemporaryDirectory() as tmp:
        concat_file = pathlib.Path(tmp) / "list.txt"
        build_concat_file(images, args.seconds, concat_file)

        filters = [
            "scale=" + args.size + ":force_original_aspect_ratio=decrease",
            "pad=" + args.size + ":(ow-iw)/2:(oh-ih)/2:color=black",
            "setsar=1",
            "fps=30",
        ]
        if args.subs:
            if not pathlib.Path(args.subs).exists():
                sys.exit("ملف الترجمة مش موجود: " + args.subs)
            subs = pathlib.Path(args.subs).resolve().as_posix()
            filters.append("subtitles='" + subs + "':force_style='FontSize=18'")

        cmd = [
            "ffmpeg", "-y",
            "-f", "concat", "-safe", "0", "-i", str(concat_file),
            "-i", str(audio),
            "-vf", ",".join(filters),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k",
            "-shortest",
            args.out,
        ]
        print("بيشتغل: ffmpeg ...")
        result = subprocess.run(cmd)
        if result.returncode != 0:
            sys.exit("FFmpeg وقف بخطأ. شوف الرسالة اللي فوق.")

    print("تم. الفيديو: " + args.out)


if __name__ == "__main__":
    main()
