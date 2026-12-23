#!/usr/bin/env python3
"""
Editor de Vídeo Autônomo — estilo Daniell Santtos.

Você entrega o vídeo bruto; ele devolve o vídeo editado:
  1. Transcreve a fala (Whisper) com tempo palavra a palavra.
  2. Gera legendas curtas sincronizadas (branco bold, sombra suave, pop-in).
  3. Quando um nome configurado é falado, mostra a plaquinha de nome com
     motion (slide-in com easeOutBack + barrinha de cor), sem cobrir o rosto.
  4. Punch-ins suaves de câmera em intervalos regulares.
  5. Fecho com o nome da marca nos últimos segundos.

Uso:
  python3 editor.py video.mp4 --names Felipe,Sérgio --brand "MIKAEL AUTOCAR"
  python3 editor.py video.mp4 --names Felipe --accent FF2D55 -o saida.mp4
  python3 editor.py video.mp4 --no-punch --model small

Requer: ffmpeg, ffprobe, Pillow, faster-whisper.
"""
import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]
TAG_ENTRY = 0.45   # s de entrada da plaquinha
TAG_EXIT = 0.30    # s de saída
TAG_HOLD = 2.4     # s visível após a entrada


def find_font():
    for f in FONT_CANDIDATES:
        if os.path.exists(f):
            return f
    raise SystemExit("Fonte bold não encontrada (instale fonts-noto ou fonts-dejavu).")


def run(cmd, **kw):
    print("+", " ".join(str(c) for c in cmd[:6]), "..." if len(cmd) > 6 else "")
    subprocess.run(cmd, check=True, **kw)


def probe(path):
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate",
        "-show_entries", "format=duration", "-of", "json", path,
    ])
    d = json.loads(out)
    st = d["streams"][0]
    num, den = st["r_frame_rate"].split("/")
    fps = round(float(num) / float(den)) or 30
    return st["width"], st["height"], fps, float(d["format"]["duration"])


def normalize(word):
    word = unicodedata.normalize("NFKD", word.lower())
    word = "".join(c for c in word if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]", "", word)


# ---------------------------------------------------------------- transcrição
def transcribe(video, workdir, model_name, language):
    from faster_whisper import WhisperModel

    audio = os.path.join(workdir, "audio.wav")
    run(["ffmpeg", "-y", "-v", "error", "-i", video,
         "-vn", "-ac", "1", "-ar", "16000", audio])
    print(f"Transcrevendo com Whisper ({model_name})...")
    model = WhisperModel(model_name, device="cpu", compute_type="int8")
    segments, _ = model.transcribe(
        audio, language=language, word_timestamps=True, vad_filter=True)
    words = []
    for seg in segments:
        for w in seg.words or []:
            text = w.word.strip()
            if text:
                words.append({"text": text, "start": w.start, "end": w.end})
    print(f"  {len(words)} palavras transcritas.")
    return words


# ------------------------------------------------------------------ legendas
def caption_chunks(words, max_words=4, max_dur=1.7, max_gap=0.45):
    chunks, cur = [], []
    for w in words:
        if cur and (len(cur) >= max_words
                    or w["end"] - cur[0]["start"] > max_dur
                    or w["start"] - cur[-1]["end"] > max_gap):
            chunks.append(cur)
            cur = []
        cur.append(w)
    if cur:
        chunks.append(cur)
    return chunks


def ass_time(t):
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def write_ass(chunks, path, width, height):
    fs = max(30, round(height * 0.052))
    margin_v = round(height * 0.075)
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Legenda,Noto Sans,{fs},&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,2,3,2,60,60,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header]
    for chunk in chunks:
        start, end = chunk[0]["start"], chunk[-1]["end"] + 0.12
        # Referência V13: caixa alta, branco com palavra principal em azul-claro
        words_up = [w["text"].upper() for w in chunk]
        hi = max(range(len(words_up)), key=lambda i: len(words_up[i]))
        if len(words_up[hi]) >= 5:
            words_up[hi] = r"{\c&H00F5D6A9&}" + words_up[hi] + r"{\c&H00FFFFFF&}"
        text = " ".join(words_up)
        # pop-in: escala 88% -> 100% com fade rápido
        effect = r"{\fad(60,40)\fscx88\fscy88\t(0,140,\fscx100\fscy100)}"
        lines.append(
            f"Dialogue: 0,{ass_time(start)},{ass_time(end)},Legenda,,0,0,0,,{effect}{text}")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


# ------------------------------------------------------------- plaquinhas
def ease_out_back(t, c1=1.70158):
    c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2


def make_tile(word, accent, font_path, scale=2, font_size=66):
    """Tile RGBA: barrinha de cor + nome branco bold com sombra suave."""
    font = ImageFont.truetype(font_path, font_size * scale)
    tmp = Image.new("RGBA", (10, 10))
    bbox = ImageDraw.Draw(tmp).textbbox((0, 0), word, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    bar_w, gap = 12 * scale, 18 * scale
    pad_x, pad_y = 20 * scale, 13 * scale
    tile_w = bar_w + gap + tw + pad_x
    tile_h = th + pad_y * 2
    ox, oy = bar_w + gap - bbox[0], pad_y - bbox[1]

    shadow = Image.new("RGBA", (tile_w, tile_h), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).text((ox, oy + 5 * scale), word, font=font,
                                 fill=(0, 0, 0, 115))
    shadow = shadow.filter(ImageFilter.GaussianBlur(4 * scale))

    bar_sh = Image.new("RGBA", (tile_w, tile_h), (0, 0, 0, 0))
    ImageDraw.Draw(bar_sh).rounded_rectangle(
        [0, pad_y - 4 * scale + 4 * scale, bar_w, pad_y + th + 8 * scale],
        radius=bar_w // 2, fill=(0, 0, 0, 90))
    bar_sh = bar_sh.filter(ImageFilter.GaussianBlur(3 * scale))

    bar = Image.new("RGBA", (tile_w, tile_h), (0, 0, 0, 0))
    ImageDraw.Draw(bar).rounded_rectangle(
        [0, pad_y - 4 * scale, bar_w, pad_y + th + 4 * scale],
        radius=bar_w // 2, fill=accent + (255,))

    main = Image.new("RGBA", (tile_w, tile_h), (0, 0, 0, 0))
    ImageDraw.Draw(main).text((ox, oy), word, font=font, fill=(255, 255, 255, 255))

    tile = Image.alpha_composite(shadow, bar_sh)
    tile = Image.alpha_composite(tile, bar)
    tile = Image.alpha_composite(tile, main)
    return tile.resize((tile_w // scale, tile_h // scale), Image.LANCZOS)


def render_tag_sequence(word, accent, font_path, width, height, fps,
                        side, outdir, prefix):
    """Sequência PNG tela-cheia da plaquinha (slide-in easeOutBack, hold, out).

    side: 'left' entra da esquerda, 'right' entra da direita.
    Posição de repouso: terço inferior, longe do centro/rosto.
    """
    os.makedirs(outdir, exist_ok=True)
    tile = make_tile(word.upper(), accent, font_path,
                     font_size=max(40, round(height * 0.061)))
    margin_x = round(width * 0.055)
    final_y = height - round(height * 0.24) - tile.height
    if side == "left":
        final_x = margin_x
        start_x = -tile.width - 40
    else:
        final_x = width - margin_x - tile.width
        start_x = width + 40

    total = TAG_ENTRY + TAG_HOLD + TAG_EXIT
    n_frames = int(total * fps)
    for i in range(n_frames):
        t = i / fps
        if t < TAG_ENTRY:
            p = ease_out_back(t / TAG_ENTRY)
            x = start_x + (final_x - start_x) * p
            alpha = min(1.0, t / (TAG_ENTRY * 0.6))
        elif t < TAG_ENTRY + TAG_HOLD:
            x, alpha = final_x, 1.0
        else:
            p = (t - TAG_ENTRY - TAG_HOLD) / TAG_EXIT
            x = final_x + (start_x - final_x) * (p ** 3)
            alpha = 1.0 - p
        frame = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        t_img = tile
        if alpha < 1.0:
            t_img = tile.copy()
            t_img.putalpha(t_img.getchannel("A").point(lambda a: int(a * alpha)))
        frame.alpha_composite(t_img, (round(x), final_y))
        frame.save(os.path.join(outdir, f"{prefix}_{i:04d}.png"))
    return total


def render_outro(brand, accent, font_path, width, height, fps, outdir, dur=3.0):
    """Fecho: nome da marca centralizado no terço inferior, fade + subida."""
    os.makedirs(outdir, exist_ok=True)
    tile = make_tile(brand.upper(), accent, font_path,
                     font_size=max(44, round(height * 0.07)))
    final_x = (width - tile.width) // 2
    final_y = height - round(height * 0.20) - tile.height
    n_frames = int(dur * fps)
    for i in range(n_frames):
        t = i / fps
        if t < 0.5:
            p = ease_out_back(t / 0.5)
            y = final_y + round((1 - p) * 46)
            alpha = min(1.0, t / 0.3)
        elif t > dur - 0.4:
            y, alpha = final_y, max(0.0, (dur - t) / 0.4)
        else:
            y, alpha = final_y, 1.0
        frame = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        t_img = tile
        if alpha < 1.0:
            t_img = tile.copy()
            t_img.putalpha(t_img.getchannel("A").point(lambda a: int(a * alpha)))
        frame.alpha_composite(t_img, (final_x, y))
        frame.save(os.path.join(outdir, f"outro_{i:04d}.png"))
    return dur


# ----------------------------------------------------------------- composição
def punch_expression(duration, every=15.0, hold=2.0, zoom=1.25):
    """Expressão de zoom(t): punch-ins suaves a cada `every` segundos."""
    terms = []
    t = every
    while t + hold < duration - 3:
        a, b = t, t + hold
        # sobe em 0.35s, segura, desce em 0.35s (smoothstep via clip)
        terms.append(
            f"({zoom - 1:.3f})*clip((t-{a:.2f})/0.35,0,1)*clip(({b:.2f}-t)/0.35,0,1)")
        t += every
    if not terms:
        return None
    return "1+" + "+".join(terms)


def compose(video, output, width, height, fps, duration, ass_path,
            overlays, punch):
    """overlays: lista de (pasta, prefixo, t_inicio)."""
    inputs = ["-i", video]
    for folder, prefix, _ in overlays:
        inputs += ["-framerate", str(fps), "-i",
                   os.path.join(folder, f"{prefix}_%04d.png")]

    filters = []
    if punch:
        expr = punch_expression(duration)
    else:
        expr = None
    if expr:
        filters.append(
            f"[0:v]scale=w='iw*({expr})':h='ih*({expr})':eval=frame,"
            f"crop={width}:{height}[base]")
    else:
        filters.append("[0:v]null[base]")

    cur = "base"
    for i, (_, _, t0) in enumerate(overlays, start=1):
        nxt = f"v{i}"
        filters.append(
            f"[{i}:v]setpts=PTS-STARTPTS+{t0:.6f}/TB[ov{i}];"
            f"[{cur}][ov{i}]overlay=0:0:enable='gte(t,{t0:.6f})':"
            f"eof_action=pass:repeatlast=0[{nxt}]")
        cur = nxt
    filters.append(f"[{cur}]ass={ass_path}[outv]")

    cmd = ["ffmpeg", "-y", "-v", "error", "-stats", *inputs,
           "-filter_complex", ";".join(filters),
           "-map", "[outv]", "-map", "0:a?",
           "-c:v", "libx264", "-preset", "medium", "-crf", "18",
           "-pix_fmt", "yuv420p", "-r", str(fps),
           "-c:a", "aac", "-b:a", "160k", output]
    run(cmd)


# ----------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description="Editor de Vídeo Autônomo")
    ap.add_argument("video", help="vídeo bruto de entrada")
    ap.add_argument("-o", "--output", help="arquivo de saída (padrão: <nome>-editado.mp4)")
    ap.add_argument("--names", default="",
                    help="nomes que ganham plaquinha quando falados, separados por vírgula")
    ap.add_argument("--brand", default="",
                    help="nome da marca para o fecho (ex.: \"MIKAEL AUTOCAR\")")
    ap.add_argument("--accent", default="00A9CE",
                    help="cor da barrinha em hex (padrão: 00A9CE, teal)")
    ap.add_argument("--model", default="small",
                    help="modelo Whisper: tiny, base, small, medium (padrão: small)")
    ap.add_argument("--language", default="pt")
    ap.add_argument("--no-punch", action="store_true",
                    help="desliga os punch-ins de câmera")
    ap.add_argument("--keep-work", action="store_true",
                    help="mantém os arquivos temporários")
    args = ap.parse_args()

    if not shutil.which("ffmpeg"):
        raise SystemExit("ffmpeg não encontrado no PATH.")
    accent = tuple(int(args.accent[i:i + 2], 16) for i in (0, 2, 4))
    font_path = find_font()
    output = args.output or re.sub(r"(\.[^.]+)?$", "-editado.mp4", args.video)

    width, height, fps, duration = probe(args.video)
    print(f"Vídeo: {width}x{height} {fps}fps {duration:.1f}s")

    workdir = tempfile.mkdtemp(prefix="editor-autonomo-")
    try:
        words = transcribe(args.video, workdir, args.model, args.language)
        if not words:
            raise SystemExit("Nenhuma fala detectada — nada para editar.")

        ass_path = os.path.join(workdir, "legendas.ass")
        write_ass(caption_chunks(words), ass_path, width, height)

        overlays = []
        names = [n.strip() for n in args.names.split(",") if n.strip()]
        name_map = {normalize(n): n for n in names}
        side = "right"
        used = []
        for w in words:
            key = normalize(w["text"])
            if key in name_map:
                t0 = max(0.0, w["start"] - 0.10)
                if used and t0 - used[-1] < TAG_ENTRY + TAG_HOLD:
                    continue  # não empilha plaquinhas
                used.append(t0)
                folder = os.path.join(workdir, f"tag{len(overlays)}")
                render_tag_sequence(name_map[key], accent, font_path,
                                    width, height, fps, side, folder, "tag")
                overlays.append((folder, "tag", t0))
                print(f"  Plaquinha {name_map[key].upper()} em {t0:.2f}s ({side})")
                side = "left" if side == "right" else "right"

        if args.brand:
            folder = os.path.join(workdir, "outro")
            dur = render_outro(args.brand, accent, font_path,
                               width, height, fps, folder)
            overlays.append((folder, "outro", max(0.0, duration - dur)))
            print(f"  Fecho {args.brand.upper()} nos últimos {dur:.0f}s")

        print("Compondo vídeo final...")
        compose(args.video, output, width, height, fps, duration,
                ass_path, overlays, punch=not args.no_punch)
        print(f"Pronto: {output}")
    finally:
        if args.keep_work:
            print(f"Arquivos temporários em {workdir}")
        else:
            shutil.rmtree(workdir, ignore_errors=True)


if __name__ == "__main__":
    main()
