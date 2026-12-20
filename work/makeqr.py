from pathlib import Path
from urllib.parse import urlsplit
import sys, cv2, qrcode, numpy as np

def make(text, path):
    link=urlsplit(text)
    assert link.scheme=='https' and link.hostname and not link.username and not link.password
    code=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,box_size=11,border=5)
    code.add_data(text,optimize=0)
    code.make(fit=True)
    im=code.make_image(fill_color='#091b2c',back_color='#ffffff').convert('RGB')
    detector=cv2.QRCodeDetector()
    pixels=np.asarray(im)
    for w in (im.width,320):
        scaled=cv2.resize(pixels,(w,w),interpolation=cv2.INTER_AREA)
        ok=detector.detectAndDecode(scaled)[0]
        if ok!=text:raise ValueError('QR readback did not match')
    im.save(path)
    print(f'QR readback passed, {im.width}x{im.height}.')
if __name__=='__main__':make(sys.argv[1],Path(sys.argv[2]))
