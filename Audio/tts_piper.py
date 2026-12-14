#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tts_piper.py — يحوّل ملف نصي إلى صوت باستخدام Piper (مجاني ومفتوح المصدر).

التثبيت مرة واحدة:
    pip install piper-tts
    python3 -m piper_tts.download_voices ar_JO-kareem-medium

أمثلة:
    # ملف واحد فيه كل الكلام
    python tts_piper.py --text script.txt --voice ar_JO-kareem-medium --out voice.wav

    # سطر واحد = ملف WAV لوحده (مفيد لما كل مشهد يبقى مقطع مستقل)
    python tts_piper.py --text script.txt --voice ar_JO-kareem-medium --lines

    # وبعد التحويل، اضبط مستوى الصوت بـ FFmpeg
    ffmpeg -i voice.wav -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 44100 voice_ready.wav
"""

import argparse
import pathlib
import subprocess
import sys


def run_piper(args: list[str]) -> None:
    """يشغّل Piper كأمر بايثون، وبيوقف بسكربت لو حصل خطأ."""
    cmd = [sys.executable, "-m", "piper_tts", *args]
    print("بيشتغل:", " ".join(cmd))
    result = subprocess.run(cmd)
    if result.returncode != 0:
        sys.exit(
            "Piper ماشتغلش. اتأكد إنك عملت: pip install piper-tts\n"
            "وإنك نزّلت الصوت: python3 -m piper_tts.download_voices " + args[1]
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="تحويل نص إلى صوت بـ Piper")
    parser.add_argument("--text", required=True, help="ملف النص (UTF-8)")
    parser.add_argument("--voice", default="ar_JO-kareem-medium", help="اسم الصوت")
    parser.add_argument("--out", default="voice.wav", help="ملف الصوت الناتج")
    parser.add_argument(
        "--lines",
        action="store_true",
        help="يعمل ملف WAV لكل سطر بدل ملف واحد",
    )
    parser.add_argument(
        "--out-dir", default="scenes", help="فولدر ملفات المقاطع (مع --lines)"
    )
    args = parser.parse_args()

    text_path = pathlib.Path(args.text)
    if not text_path.exists():
        sys.exit(f"ملف النص مش موجود: {text_path}")

    text = text_path.read_text(encoding="utf-8").strip()
    if not text:
        sys.exit("ملف النص فاضي.")

    if args.lines:
        pathlib.Path(args.out_dir).mkdir(parents=True, exist_ok=True)
        run_piper(["-m", args.voice, "--input-file", str(text_path), "--output-dir", args.out_dir])
        print(f"تم. المقاطع في الفولدر: {args.out_dir}")
    else:
        run_piper(["-m", args.voice, "-f", args.out, "--", text])
        print(f"تم. الصوت في: {args.out}")


if __name__ == "__main__":
    main()
