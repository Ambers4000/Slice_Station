import os
import qrcode
from PIL import Image, ImageDraw

def generate_print_ready_qr():
    url = "https://slicestation.netlify.app/"
    
    # High-resolution QR Code (box_size=30 for 300 DPI ultra-crisp print quality)
    qr = qrcode.QRCode(
        version=3,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=30,
        border=4,
    )
    qr.add_data(url)
    qr.make(fit=True)

    matrix = qr.get_matrix()
    size_in_modules = len(matrix)
    box_size = 30
    border = 4
    
    img_size = (size_in_modules + border * 2) * box_size
    img = Image.new("RGB", (img_size, img_size), "#FFFDF7")
    draw = ImageDraw.Draw(img)

    dot_color = "#143017"    # Deep Forest Green
    terracotta = "#D25427"   # Terracotta Accent

    # Helper: Identify 3 Corner Finder Eyes (7x7 modules)
    def is_finder_eye(r, c):
        if r < 7 and c < 7: return True
        if r < 7 and c >= size_in_modules - 7: return True
        if r >= size_in_modules - 7 and c < 7: return True
        return False

    # 2. Draw Data Modules as Smooth Rounded Dots
    for r in range(size_in_modules):
        for c in range(size_in_modules):
            if matrix[r][c] and not is_finder_eye(r, c):
                x = (c + border) * box_size
                y = (r + border) * box_size
                pad = 3.0
                draw.ellipse(
                    (x + pad, y + pad, x + box_size - pad, y + box_size - pad),
                    fill=dot_color
                )

    # 3. ISO Finder Eyes
    def draw_iso_finder_eye(top_row, left_col):
        x = (left_col + border) * box_size
        y = (top_row + border) * box_size
        w = 7 * box_size

        draw.rectangle((x, y, x + w, y + w), fill=dot_color)
        draw.rectangle((x + box_size, y + box_size, x + w - box_size, y + w - box_size), fill="#FFFDF7")
        draw.rectangle((x + 2 * box_size, y + 2 * box_size, x + 5 * box_size, y + 5 * box_size), fill=terracotta)

    draw_iso_finder_eye(0, 0)
    draw_iso_finder_eye(0, size_in_modules - 7)
    draw_iso_finder_eye(size_in_modules - 7, 0)

    # 4. Multi-Ring Pizza Emblem Badge
    emblem_radius_modules = 4.2
    emblem_px_size = int(emblem_radius_modules * 2 * box_size)
    
    badge = Image.new("RGBA", (emblem_px_size, emblem_px_size), (0, 0, 0, 0))
    b_draw = ImageDraw.Draw(badge)
    
    b_draw.ellipse((0, 0, emblem_px_size, emblem_px_size), fill=terracotta)
    b_draw.ellipse((8, 8, emblem_px_size - 8, emblem_px_size - 8), fill="#FFFDF7")
    b_draw.ellipse((16, 16, emblem_px_size - 16, emblem_px_size - 16), fill="#143017")
    
    cx, cy = emblem_px_size / 2, emblem_px_size / 2
    pr = emblem_px_size * 0.32

    tip = (cx, cy + pr * 0.82)
    t_left = (cx - pr * 0.65, cy - pr * 0.55)
    t_right = (cx + pr * 0.65, cy - pr * 0.55)

    crust_box = (cx - pr * 0.78, cy - pr * 0.75, cx + pr * 0.78, cy - pr * 0.35)
    b_draw.chord(crust_box, 200, 340, fill="#E07A5F")

    b_draw.polygon([tip, t_left, t_right], fill="#FFB703")
    b_draw.polygon([tip, t_left, t_right], outline=terracotta, width=4)

    dot_r = max(4, int(emblem_px_size * 0.055))
    b_draw.ellipse((cx - pr * 0.28 - dot_r, cy - pr * 0.15 - dot_r, cx - pr * 0.28 + dot_r, cy - pr * 0.15 + dot_r), fill="#C93B2B")
    b_draw.ellipse((cx + pr * 0.22 - dot_r, cy - pr * 0.25 - dot_r, cx + pr * 0.22 + dot_r, cy - pr * 0.25 + dot_r), fill="#81B29A")
    b_draw.ellipse((cx - dot_r, cy + pr * 0.25 - dot_r, cx + dot_r, cy + pr * 0.25 + dot_r), fill="#C93B2B")

    cx_pos = (img_size - emblem_px_size) // 2
    cy_pos = (img_size - emblem_px_size) // 2
    
    clear_draw = ImageDraw.Draw(img)
    clear_draw.ellipse((cx_pos - 10, cy_pos - 10, cx_pos + emblem_px_size + 10, cy_pos + emblem_px_size + 10), fill="#FFFDF7")

    img.paste(badge, (cx_pos, cy_pos), badge)

    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'frontend', 'images'))
    os.makedirs(base_dir, exist_ok=True)
    
    # Save JPG, PNG, and PDF print formats
    jpg_path = os.path.join(base_dir, 'qr_code_print.jpg')
    png_path = os.path.join(base_dir, 'qr_code_print.png')
    pdf_path = os.path.join(base_dir, 'qr_code_print.pdf')
    web_png_path = os.path.join(base_dir, 'qr_code.png')

    img.save(jpg_path, 'JPEG', quality=98)
    img.save(png_path, 'PNG')
    img.save(pdf_path, 'PDF', resolution=300.0)
    
    # Web preview resize
    web_img = img.resize((600, 600), Image.LANCZOS)
    web_img.save(web_png_path, 'PNG')

    print(f"[PRINT EXPORT SUCCESS]:")
    print(f" - JPG: {jpg_path}")
    print(f" - PNG: {png_path}")
    print(f" - PDF: {pdf_path}")

if __name__ == '__main__':
    generate_print_ready_qr()
