"""Cut the judoka photos to the three shapes the site uses. python3 radar/photos/crop.py <folder of originals>
wide (3:2) is the dashboard card on a computer, tall (4:5) sits beside the name on a phone, face is the round one in the list.
Only cropping: no color or light changes, so "cropped" in the credit is the whole truth."""
import os, sys
from PIL import Image, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1]
# slug: file, wide (x, y, width), tall (x, y, width), face (center x, center y, side), in pixels of the original
C = {
    'ashpiz': ('15a1272.webp', (620, 230, 780), (790, 230, 560), (1000, 410, 340)),
    'kerem-primo': ('15a4065.webp', (0, 120, 1600), (230, 130, 1120), (790, 420, 620)),
    'gefen-primo': ('15a9845.webp', (60, 40, 1100), (130, 60, 760), (520, 420, 540)),
    'hershko': ('hershko.jpg', (20, 100, 900), (70, 100, 800), (466, 330, 460)),
    'lanir': ('lanir.jpg', (385, 440, 640), (505, 430, 400), (700, 545, 170)),
    'sharir': ('sharir.jpg', (60, 60, 960), (130, 60, 760), (440, 320, 420)),
    'malca': ('malca.jpg', (17, 0, 483), (165, 0, 257), (280, 130, 240)),
    'nelson-levy': ('nelson-levy.jpg', (10, 10, 480), (50, 10, 440), (262, 172, 270)),
}
for s, (f, w, t, a) in C.items():
    im = ImageOps.exif_transpose(Image.open(os.path.join(SRC, f))).convert('RGB')
    for k, box, size in (('wide', (w[0], w[1], w[0] + w[2], w[1] + w[2] * 2 // 3), (760, 507)),
                         ('tall', (t[0], t[1], t[0] + t[2], t[1] + t[2] * 5 // 4), (400, 500)),
                         ('face', (a[0] - a[2] // 2, a[1] - a[2] // 2, a[0] + a[2] // 2, a[1] + a[2] // 2), (120, 120))):
        assert box[0] >= 0 and box[1] >= 0 and box[2] <= im.width and box[3] <= im.height, (s, k, box, im.size)
        im.crop(box).resize(size, Image.LANCZOS).save(os.path.join(HERE, f'{s}-{k}.jpg'), quality=82, progressive=True)
