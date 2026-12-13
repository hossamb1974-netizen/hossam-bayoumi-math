# Recolor a booklet cover (page 1): shift the green theme hue to another colour, keep the teacher photo as it is.
# The cover becomes one high-resolution image; its link annotations stay.
import sys, io, pikepdf, pypdfium2 as pdfium, numpy as np, cv2
from PIL import Image
def run(path, shift_deg, photo=(71, 544, 241, 771), S=4.2):
    doc = pdfium.PdfDocument(path); pg = doc[0]; W, H = pg.get_size()
    rgb = np.array(pg.render(scale=S).to_pil().convert('RGB'))
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV_FULL).astype(np.int32)   # hue 0..255
    h, s = hsv[..., 0], hsv[..., 1]
    green = (h > 50) & (h < 140) & (s > 12)
    hsv[..., 0] = np.where(green, (h + int(shift_deg / 360 * 256)) % 256, h)
    out = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB_FULL)
    # keep the photo itself: inside the arch-shaped frame (rectangle with a half-circle top), minus the frame band
    x0, y0, x1, y1 = [v * S for v in photo]; m = 6.5 * S
    r = (x1 - x0) / 2; cx, cy = x0 + r, y0 + r
    yy, xx = np.mgrid[0:out.shape[0], 0:out.shape[1]]
    inner = (xx > x0 + m) & (xx < x1 - m) & (yy < y1 - m) & (
        ((yy >= cy) ) | (((xx - cx) ** 2 + (yy - cy) ** 2) < (r - m) ** 2))
    out[inner] = rgb[inner]
    doc.close()
    buf = io.BytesIO(); Image.fromarray(out).save(buf, 'JPEG', quality=92)
    pdf = pikepdf.open(path, allow_overwriting_input=True); page = pdf.pages[0]
    img = pikepdf.Stream(pdf, buf.getvalue(), Type=pikepdf.Name.XObject, Subtype=pikepdf.Name.Image,
                         Width=out.shape[1], Height=out.shape[0], ColorSpace=pikepdf.Name.DeviceRGB,
                         BitsPerComponent=8, Filter=pikepdf.Name.DCTDecode)
    page.obj.Resources = pikepdf.Dictionary(XObject=pikepdf.Dictionary(Im0=img))
    page.obj.Contents = pdf.make_stream(f'q {W:.4f} 0 0 {H:.4f} 0 0 cm /Im0 Do Q'.encode())
    pdf.save(path)
if __name__ == '__main__':
    shift = float(sys.argv[1])
    for f in sys.argv[2:]: run(f, shift); print('ok', f.split('/')[-1])
