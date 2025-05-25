import qrcode
website_link = "https://busybeegallery.com"

qr = qrcode.QRCode(version=1,box_size=5,border=5)
qr.add_data(website_link)
qr.make()

img = qr.make_image(fill_color="black", back_color="white")
img.save("qr_code.png")
# The QR code has been generated and saved as 'qr_code.png'
# You can now use this QR code to link to the specified website.
# To view the QR code, you can open the 'qr_code.png' file in an image viewer.
# To run this code, you need to have the 'qrcode' library installed.