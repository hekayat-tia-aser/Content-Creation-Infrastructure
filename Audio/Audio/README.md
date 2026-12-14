# Audio — الصوت

المجلد ده مسؤول عن مرحلة الصوت: من نص مكتوب لكلام مسموع نظيف.

## الأدوات

| الأداة | بتعمل إيه | الرخصة | آخر تعديل |
| --- | --- | --- | --- |
| Piper (`OHF-Voice/piper1-gpl`) | تحويل النص لكلام على الجهاز، فيه أصوات عربي | GPL-3.0 | 2026-12-14 |
| edge-tts (اختياري) | أصوات مايكروسوفت المجانية أونلاين، فيها أصوات مصرية | LGPL-3.0 | 2026-12-08 |
| DeepFilterNet | شيل دوشة الخلفية | Apache-2.0 أو MIT | 2026-11-06 |
| FFmpeg | ضبط مستوى الصوت والقص | LGPL-2.1+ | 2026-12-14 |

## الخطوات

### ١. نص لكل مشهد

خلي كل مشهد في سطر لوحده في ملف `script.txt`. السطر الواحد = مقطع صوتي واحد.

### ٢. تحويل النص لكلام بـ Piper

```sh
pip install piper-tts
python3 -m piper_tts.download_voices ar_JO-kareem-medium
python3 -m piper_tts -m ar_JO-kareem-medium -f voice.wav -- "الكلام اللي عايز تسمعه"
```

أو استخدم السكربت الجاهز:

```sh
python tts_piper.py --text script.txt --voice ar_JO-kareem-medium --out voice.wav
```

الأصوات العربي المتاحة في Piper: `ar_JO-kareem-low` و `ar_JO-kareem-medium` و `ar_JO-clartts-medium`.

### ٣. تنضيف الصوت (لو فيه دوشة)

```sh
# DeepFilterNet: اتبع خطوات التثبيت في صفحة المستودع، وبعدها:
deepFilter input.wav -o cleaned/
```

### ٤. ضبط مستوى الصوت (مهم للنشر)

```sh
ffmpeg -i voice.wav -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 44100 voice_ready.wav
```

`-16` ده مستوى الصوت المناسب لليوتيوب والتيك توك. الصوت الهادي بيتقفل، والعالي بيتقص.

### ٥. قص الصوت على المشاهد

```sh
ffmpeg -i voice_ready.wav -ss 00:00:03.5 -to 00:00:09.0 scene_02.wav
```

## ملاحظات

- سجّل بصوت هادي، وابعد عن التكييف والمراوح.
- Piper مجاني وبيشتغل بدون إنترنت، بس صوته روبوتي شوية. لو محتاج صوت أقرب للبشري، جرّب `edge-tts` (بيحتاج إنترنت).
- خلي مستوى الصوت النهائي حوالي `-16 LUFS` وده اللي بيستخدمه يوتيوب.
