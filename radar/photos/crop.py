"""Cut the photos of the athletes to the three shapes the site uses. python3 radar/photos/crop.py <folder of originals>
wide (3:2) is the dashboard card on a computer, tall (4:5) sits beside the name on a phone, face is the round one in the list.
Only cropping: no color or light changes, so "cropped" in the credit is the whole truth."""
import io, os, sys
from PIL import Image, ImageCms, ImageOps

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
# The other sports, measured on a copy 500 pixels wide so that any size of the original works. None: that shape is not used.
C5 = {
    'dolgopyat': ('dolgopyat_0.jpg', (45, 135, 430), (115, 165, 260), None),
    'yakovlev': ('yakovlev_0.jpg', (0, 25, 500), (0, 25, 500), None),
    'kapitolnik': ('kapitolnik_0_3840.jpg', (105, 280, 240), (155, 275, 130), None),
    'rg-group': ('rg-group_0.jpg', (0, 0, 500), (120, 0, 266), None),
    'elazar': ('elazar_0_3840.jpg', (222, 12, 126), (228, 14, 116), None),
    'munits': ('munits_0.jpg', None, None, (315, 85, 150)),
    'shuster': ('shuster_0.jpg', None, None, (246, 220, 230)),
    'gorbenko': ('gorbenko_0.jpg', None, None, (240, 170, 260)),
    'loktev': ('loktev_0.jpg', None, None, (250, 220, 420)),
    'polonsky': ('polonsky_0.jpg', None, None, (240, 180, 330)),
    'ben-shitrit': ('ben-shitrit_0.jpg', None, None, (247, 82, 150)),
    'kartavi': ('kartavi_0.jpg', None, None, (240, 160, 210)),
    'cheruti': ('cheruti_0.jpg', None, None, (242, 125, 88)),
    'teferi': ('teferi_2.jpg', None, None, (270, 165, 300)),
    'alame': ('alame_0.jpg', None, None, (159, 90, 90)),
    'ayale': ('ayale_0.jpg', None, None, (238, 145, 110)),
}
for s, (f, w, t, a) in {**C, **C5}.items():
    if not os.path.exists(os.path.join(SRC, f)):
        print('no original, kept as is:', s)
        continue
    im = ImageOps.exif_transpose(Image.open(os.path.join(SRC, f)))
    icc = im.info.get('icc_profile')
    im = im.convert('RGB')
    if icc:      # a phone's wide color profile: the same colors, written the way every browser reads them
        im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)), ImageCms.createProfile('sRGB'))
    z = im.width / 500 if s in C5 else 1
    w, t, a = ([v * z for v in x] if x else None for x in (w, t, a))
    for k, box, size in (('wide', w and (w[0], w[1], w[0] + w[2], w[1] + w[2] * 2 // 3), (760, 507)),
                         ('tall', t and (t[0], t[1], t[0] + t[2], t[1] + t[2] * 5 // 4), (400, 500)),
                         ('face', a and (a[0] - a[2] // 2, a[1] - a[2] // 2, a[0] + a[2] // 2, a[1] + a[2] // 2), (120, 120))):
        if not box: continue
        box = tuple(round(v) for v in box)
        assert box[0] >= 0 and box[1] >= 0 and box[2] <= im.width and box[3] <= im.height, (s, k, box, im.size)
        im.crop(box).resize(size, Image.LANCZOS).save(os.path.join(HERE, f'{s}-{k}.jpg'), quality=82, progressive=True)
