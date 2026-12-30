#!/usr/bin/env python3
"""The archive pictures (R18b): crops of US government documents, laid over our own made pictures with the spoken lines marked.
  python3 content/2026-12-30-anthropic/visuals/docs.py <folder holding A.pdf C.pdf F.pdf, outside the repo>
The PDFs' addresses and sha256 are below; rows in visuals/sources.yaml. Emblems and the GPO stamp are cropped out. Writes visuals/archive/<picture>.jpg."""
import hashlib, pathlib, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = pathlib.Path(__file__).resolve().parent
PDF = dict(A=('https://www.congress.gov/crs_external_products/R/PDF/R48646/R48646.3.pdf', '0e72034140fd'),
           C=('https://www.govinfo.gov/content/pkg/CHRG-118shrg53503/pdf/CHRG-118shrg53503.pdf', '2350cd8a1803'),
           F=('https://www.congress.gov/crs_external_products/IF/PDF/IF12899/IF12899.4.pdf', '7ce0b45c2021'))
# picture: (file, page, crop in PDF points, marked boxes in points)
PICS = {
    'doc_p01_title': ('A', 1, (70, 181, 534, 206), [(72, 185, 202, 203)]),            # the report's title line only, large
    'doc_p13_cover': ('C', 1, (150, 90, 468, 405), [(270, 388, 340, 399)]),
    'doc_p13_seats': ('C', 18, (140, 139, 470, 184), [(441, 143, 466, 153), (146, 153, 465, 163), (146, 163, 183, 173)]),
    'doc_p20_cloud': ('F', 1, (72.6, 234.6, 293, 246), [(73, 234, 291, 245)]),              # the spoken phrase only, large
    'doc_p25_centre': ('A', 8, (270, 199, 458, 213), [(309, 200, 454, 212)]),            # three words and their neighbour, large
    'doc_p46_300m': ('C', 18, (140, 223, 470, 263.5), [(157, 223, 465, 233), (146, 233, 465, 243), (156, 253, 353, 263)]),
    'doc_p51_contents': ('C', 3, (140, 200, 475, 382.6), [(147, 343, 444, 352), (254, 241, 358, 250)]),
}
# each page lies on the made picture it replaced under the same words, dimmed, so the seven do not read as one repeated picture
GROUND = {'doc_p01_title': 'an_p01_03', 'doc_p13_cover': 'an_p13_01', 'doc_p13_seats': 'an_p13_04', 'doc_p20_cloud': 'an_p20_03',
          'doc_p25_centre': 'an_p25_02', 'doc_p46_300m': 'an_p46_03', 'doc_p51_contents': 'an_p51_02'}
LIGHT = 0.6
W, H, AREA = 1920, 1080, (170, 270, 1180, 970)          # the words on screen take the right third; room round the page for the slow camera move
WIDE = {'doc_p13_seats': (130, 270, 960, 970),          # a quotation card is wider than a label
        'doc_p25_centre': (100, 480, 1060, 1040), 'doc_p46_300m': (240, 230, 1200, 740)}

def page(pdf, n, dpi, tmp):
    out = pathlib.Path(tmp) / f'{pdf.stem}{n}_{dpi}'
    if not out.with_suffix('.png').exists(): subprocess.run(['pdftoppm', '-f', str(n), '-l', str(n), '-r', str(dpi), '-png', '-singlefile', str(pdf), str(out)], check=True)
    return Image.open(out.with_suffix('.png')).convert('RGB')

def main(folder):
    folder = pathlib.Path(folder); (HERE / 'archive').mkdir(exist_ok=True)
    for k, (url, sha) in PDF.items():
        if not hashlib.sha256((folder / f'{k}.pdf').read_bytes()).hexdigest().startswith(sha): sys.exit(f'{k}.pdf is not the file read on 30 Dec 2026 ({url})')
    with tempfile.TemporaryDirectory() as tmp:
        for name, (doc, n, crop, marks) in PICS.items():
            area = WIDE.get(name, AREA); aw, ah = area[2] - area[0], area[3] - area[1]; pad = 36
            s = min((aw - 2 * pad) / (crop[2] - crop[0]), (ah - 2 * pad) / (crop[3] - crop[1])); dpi = int(round(s * 72)); s = dpi / 72
            im = page(folder / f'{doc}.pdf', n, dpi, tmp).crop(tuple(int(v * s) for v in crop))
            if marks:
                hi = Image.new('RGB', im.size, 'white'); d = ImageDraw.Draw(hi)
                for x0, y0, x1, y1 in marks: d.rectangle([(x0 - crop[0]) * s - 4, (y0 - crop[1]) * s, (x1 - crop[0]) * s + 4, (y1 - crop[1]) * s], fill=(255, 222, 70))
                im = ImageChops.multiply(im, hi)
            sheet = Image.new('RGB', (im.width + 2 * pad, max(im.height + 2 * pad, 300)), 'white')
            sheet.paste(im, (pad, (sheet.height - im.height) // 2))
            under = Image.open(HERE / 'backgrounds' / f'{GROUND[name]}.jpg').convert('RGB').resize((W, H)).filter(ImageFilter.GaussianBlur(3))
            out = Image.fromarray((np.asarray(under, np.float32) * LIGHT).astype(np.uint8))
            x, y = area[0] + (aw - sheet.width) // 2, area[1] + (ah - sheet.height) // 2
            shade = Image.new('L', (W, H), 0); ImageDraw.Draw(shade).rectangle([x + 14, y + 26, x + sheet.width + 14, y + sheet.height + 26], fill=190)
            out.paste((0, 0, 0), (0, 0), shade.filter(ImageFilter.GaussianBlur(24)))
            out.paste(sheet, (x, y))
            out.save(HERE / 'archive' / f'{name}.jpg', quality=92)
            print(name, doc, n, f'{s:.1f} px a point')

if __name__ == '__main__': main(sys.argv[1])
