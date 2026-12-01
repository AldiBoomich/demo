"""Draw every crop frame from tools/photos.py on its source photo, to check framing before cutting.

Usage (from the repo root):  python -I tools/crops_preview.py <out_dir> [slug ...]
Writes <out_dir>/crops-<slug>.jpg: one tile per role, green = kept area, red = blurred plates.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from photos import JOBS, SRC  # noqa: E402


def frame(w, h, ratio, cx, cy):
	if w / h > ratio:
		cw, ch = int(h * ratio), h
	else:
		cw, ch = w, int(w / ratio)
	left = min(max(0, int(cx * w - cw / 2)), w - cw)
	top = min(max(0, int(cy * h - ch / 2)), h - ch)
	return left, top, left + cw, top + ch


def main():
	out = sys.argv[1]
	slugs = sys.argv[2:] or list(JOBS)
	os.makedirs(out, exist_ok=True)
	try:
		font = ImageFont.truetype("arialbd.ttf", 22)
	except OSError:
		font = ImageFont.load_default()
	TH = 420
	for slug in slugs:
		tiles = []
		for role, (f, ratio, cx, cy, plates) in JOBS[slug].items():
			im = Image.open(os.path.join(SRC, slug, f + ".jpg")).convert("RGB")
			w, h = im.size
			x0, y0, x1, y1 = frame(w, h, ratio, cx, cy)
			k = TH / h
			t = im.resize((int(w * k), TH))
			dim = Image.new("RGB", t.size, "black")
			mask = Image.new("L", t.size, 150)
			ImageDraw.Draw(mask).rectangle((x0 * k, y0 * k, x1 * k, y1 * k), fill=0)
			t.paste(dim, (0, 0), mask)
			d = ImageDraw.Draw(t)
			d.rectangle((x0 * k, y0 * k, x1 * k, y1 * k), outline="lime", width=3)
			for b in plates:
				d.rectangle((b[0] * t.width, b[1] * TH, b[2] * t.width, b[3] * TH), outline="red", width=3)
			d.text((6, 4), f"{role} {f} cy={cy}", fill="yellow", font=font, stroke_width=2, stroke_fill="black")
			tiles.append(t)
		sheet = Image.new("RGB", (sum(t.width for t in tiles) + 8 * len(tiles), TH), "white")
		x = 0
		for t in tiles:
			sheet.paste(t, (x, 0))
			x += t.width + 8
		path = os.path.join(out, f"crops-{slug}.jpg")
		sheet.save(path, quality=80)
		print(path)


if __name__ == "__main__":
	main()
