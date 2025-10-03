import qrcode

code = "aj71-qr-code-very-secure"
img = qrcode.make(code)
img.save("qr_code.png")