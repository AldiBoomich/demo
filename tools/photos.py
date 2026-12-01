"""Crop the studios' own 2GIS photos for their draft pages and blur licence plates.

Usage (from the repo root):  python -I tools/photos.py
Sources: _src/photos/<slug>/NN.jpg (downloaded from the studio's public 2GIS card, 1280 px).
Output:  <slug>/img/<role>-<w>.webp
Boxes and centres are fractions of the source image.
"""
import json
import os

from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "_src", "photos")

# role: (file, ratio, cx, cy, [plate boxes])
JOBS = {
	"swag": {
		"hero": ("05", 7 / 5, .5, .55, []),
		"w1": ("02", 3 / 2, .5, .57, []),
		"w2": ("03", 4 / 5, .5, .55, [(.78, .645, .95, .725)]),
		"w3": ("10", 3 / 2, .5, .55, []),
		"w4": ("09", 3 / 2, .5, .55, []),
	},
	"fierce": {
		"hero": ("02", 7 / 5, .5, .56, [(.47, .6, .83, .7)]),
		"w1": ("06", 3 / 2, .5, .42, []),
		"w2": ("03", 4 / 5, .5, .5, []),
		"w3": ("04", 3 / 2, .5, .5, []),
		"w4": ("07", 3 / 2, .5, .5, []),
		"bay": ("08", 3 / 2, .5, .5, []),
	},
	"central": {
		"hero": ("03", 7 / 5, .5, .5, []),
		"w1": ("06", 3 / 2, .5, .5, []),
		"w2": ("12", 4 / 5, .5, .5, []),
		"w3": ("01", 3 / 2, .5, .45, [(.07, .49, .38, .61)]),
		"w4": ("02", 3 / 2, .45, .5, []),
		"bay": ("13", 3 / 2, .5, .45, []),
	},
	"izi": {
		"hero": ("08", 7 / 5, .5, .5, [(.22, .67, .42, .78)]),
		"w1": ("02", 3 / 2, .5, .33, []),
		"w2": ("12", 4 / 5, .5, .55, [(0, .68, .1, .8)]),
		"w3": ("13", 3 / 2, .5, .55, [(.71, .64, .88, .74)]),
		"w4": ("03", 3 / 2, .5, .55, []),
		"bay": ("10", 3 / 2, .5, .5, []),
	},
	"an": {
		"hero": ("04", 7 / 5, .5, .46, []),
		"w1": ("08", 3 / 2, .5, .55, []),
		"w2": ("02", 4 / 5, .5, .5, [(.71, .65, .91, .73)]),
		"w3": ("05", 3 / 2, .5, .5, [(.14, .58, .4, .7)]),
		"w4": ("09", 3 / 2, .5, .58, [(.52, .645, .56, .69)]),
		"bay": ("01", 3 / 2, .5, .5, []),
	},
	"ali": {
		"hero": ("01", 7 / 5, .5, .5, []),
		"w1": ("02", 3 / 2, .5, .43, [(.02, .45, .16, .55)]),
		"w2": ("07", 4 / 5, .5, .55, []),
		"w3": ("10", 3 / 2, .5, .55, []),
		"w4": ("13", 3 / 2, .5, .5, []),
		"bay": ("03", 3 / 2, .5, .5, []),
	},
	"argymaq": {
		"hero": ("01", 7 / 5, .42, .5, [(.24, .6, .39, .71)]),
		"w1": ("02", 3 / 2, .55, .5, [(.74, .63, .815, .71)]),
		"w2": ("03", 3 / 2, .5, .42, [(.6, .7, 1, .86)]),
	},
	"kn": {
		"hero": ("04", 7 / 5, .5, .6, []),
		"w1": ("02", 3 / 2, .5, .56, [(.66, .63, .9, .73)]),
		"w2": ("07", 4 / 5, .5, .45, []),
		"w3": ("13", 3 / 2, .5, .5, []),
		"w4": ("05", 3 / 2, .5, .6, [(.09, .66, .31, .76)]),
		"bay": ("03", 3 / 2, .5, .5, [(.17, .56, .35, .66)]),
	},
	"ti": {
		"hero": ("02", 7 / 5, .5, .5, [(.67, .54, .84, .62), (.86, .45, .99, .54)]),
		"w1": ("10", 3 / 2, .5, .55, [(.33, .56, .52, .64)]),
		"w2": ("04", 4 / 5, .5, .5, [(.1, .55, .37, .64)]),
		"w3": ("11", 3 / 2, .5, .58, [(.15, .64, .33, .71)]),
		"w4": ("14", 3 / 2, .5, .7, [(.68, .77, .9, .87)]),
		"bay": ("06", 3 / 2, .5, .68, [(.08, .81, .3, .9)]),
	},
	"dos": {
		"hero": ("21", 7 / 5, .5, .5, []),
		"w1": ("05", 3 / 2, .5, .5, [(.05, .5, .12, .62)]),
		"w2": ("09", 4 / 5, .5, .5, []),
		"w3": ("06", 3 / 2, .5, .65, [(0, .64, .09, .75)]),
		"w4": ("12", 3 / 2, .5, .56, []),
		"bay": ("17", 3 / 2, .5, .57, []),
	},
	"promaster": {
		"hero": ("03", 7 / 5, .5, .5, []),
		"w1": ("09", 3 / 2, .5, .5, [(.1, .49, .26, .6)]),
		"w2": ("01", 4 / 5, .5, .5, [(.36, .68, .65, .77)]),
		"w3": ("08", 3 / 2, .5, .56, []),
		"w4": ("15", 3 / 2, .5, .6, []),
		"bay": ("12", 3 / 2, .5, .5, [(.03, .58, .16, .66), (.2, .7, .31, .82)]),
	},
	"techsector": {
		"hero": ("03", 7 / 5, .5, .5, []),
		"w1": ("07", 3 / 2, .5, .35, []),
		"w2": ("16", 4 / 5, .5, .5, []),
		"w3": ("09", 3 / 2, .5, .5, []),
		"w4": ("06", 3 / 2, .5, .5, []),
		"bay": ("17", 3 / 2, .5, .44, []),
	},
}
SIZES = {7 / 5: (1400, 800), 3 / 2: (1400, 800), 4 / 5: (800, 480)}


def blur(im, box):
	"""Hide a licence plate: grow the box a little, pixelate coarsely, then blur."""
	w, h = im.size
	gx, gy = (box[2] - box[0]) * .12, (box[3] - box[1]) * .15
	x0, y0 = int(max(0, box[0] - gx) * w), int(max(0, box[1] - gy) * h)
	x1, y1 = int(min(1, box[2] + gx) * w), int(min(1, box[3] + gy) * h)
	region = im.crop((x0, y0, x1, y1))
	small = region.resize((max(1, (x1 - x0) // 28), max(1, (y1 - y0) // 28)), Image.BILINEAR)
	im.paste(small.resize(region.size, Image.BILINEAR).filter(ImageFilter.GaussianBlur(10)), (x0, y0))


def crop(im, ratio, cx, cy):
	w, h = im.size
	if w / h > ratio:  # too wide: keep height
		cw, ch = int(h * ratio), h
	else:
		cw, ch = w, int(w / ratio)
	left = min(max(0, int(cx * w - cw / 2)), w - cw)
	top = min(max(0, int(cy * h - ch / 2)), h - ch)
	return im.crop((left, top, left + cw, top + ch))



def main():
	for slug, roles in JOBS.items():
		out = os.path.join(ROOT, slug, "img")
		os.makedirs(out, exist_ok=True)
		for old in os.listdir(out):
			os.remove(os.path.join(out, old))
		manifest = {}
		for role, (f, ratio, cx, cy, plates) in roles.items():
			im = Image.open(os.path.join(SRC, slug, f + ".jpg")).convert("RGB")
			for b in plates:
				blur(im, b)
			im = crop(im, ratio, cx, cy)
			manifest[role] = {}
			for size, width in zip(("l", "s"), SIZES[ratio]):
				width = min(width, im.width)
				height = round(width / ratio)
				im.resize((width, height), Image.LANCZOS).save(os.path.join(out, f"{role}-{size}.webp"), "WEBP", quality=76, method=6)
				manifest[role][size] = [width, height]
		with open(os.path.join(out, "manifest.json"), "w", encoding="utf-8") as fh:
			json.dump(manifest, fh)
		print(slug, {k: v["l"] for k, v in manifest.items()})


if __name__ == "__main__":
	main()
