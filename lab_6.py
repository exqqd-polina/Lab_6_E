import math
from PIL import Image

def read_png(filename):
    img = Image.open(filename)
    if img.mode != 'RGB':
        img = img.convert('RGB')
    width, height = img.size
    pixel_data = img.load()
    pixel_matrix = []
    for y in range(height):
        row = []
        for x in range(width):
            row.append(pixel_data[x, y])
        pixel_matrix.append(row)
    img.close()
    return width, height, pixel_matrix

def write_ppm(filename, width, height, pixels, max_val=255):
    with open(filename, 'w') as f:
        f.write("P3\n")
        f.write(f"{width} {height}\n")
        f.write(f"{max_val}\n")
        for y in range(height):
            line_parts = []
            for x in range(width):
                r, g, b = pixels[y][x]
                line_parts.extend([str(r), str(g), str(b)])
            line = " ".join(line_parts)
            while len(line) > 70:
                split_pos = line[:70].rfind(' ')
                if split_pos == -1:
                    split_pos = 70
                f.write(line[:split_pos] + "\n")
                line = line[split_pos+1:].lstrip()
            if line:
                f.write(line + "\n")

def create_blank_image(width, height, bg_color=(0, 0, 0)):
    return [[bg_color for _ in range(width)] for _ in range(height)]

def affine_transform(pixels, tx=50, ty=30, angle=45):
    height = len(pixels)
    width = len(pixels[0])
    result = create_blank_image(width, height, (255, 255, 255))
    angle_rad = math.radians(angle)
    cos_a = math.cos(angle_rad)
    sin_a = math.sin(angle_rad)
    cx = width / 2.0
    cy = height / 2.0
    for y in range(height):
        for x in range(width):
            x1 = x - cx
            y1 = y - cy
            x2 = x1 * cos_a + y1 * sin_a
            y2 = -x1 * sin_a + y1 * cos_a
            x_src = int(round(x2 + cx - tx))
            y_src = int(round(y2 + cy - ty))
            if 0 <= x_src < width and 0 <= y_src < height:
                result[y][x] = pixels[y_src][x_src]
    return result

def inverse_affine_transform(pixels, tx=50, ty=30, angle=45):
    height = len(pixels)
    width = len(pixels[0])
    result = create_blank_image(width, height, (255, 255, 255))
    angle_rad = math.radians(angle)
    cos_a = math.cos(angle_rad)
    sin_a = math.sin(angle_rad)
    cx = width / 2.0
    cy = height / 2.0
    for y in range(height):
        for x in range(width):
            x1 = x + tx
            y1 = y + ty
            x2 = x1 - cx
            y2 = y1 - cy
            x3 = x2 * cos_a - y2 * sin_a
            y3 = x2 * sin_a + y2 * cos_a
            x_dst = int(round(x3 + cx))
            y_dst = int(round(y3 + cy))
            if 0 <= x_dst < width and 0 <= y_dst < height:
                result[y][x] = pixels[y_dst][x_dst]
    return result

def polynomial_transform(pixels):
    height = len(pixels)
    width = len(pixels[0])
    result = create_blank_image(width, height, (255, 255, 255))
    for y in range(height):
        for x in range(width):
            if width > 1:
                x_norm = x / (width - 1)
            else:
                x_norm = 0
            if x_norm >= 0:
                if x_norm < 1e-10:
                    x_src_norm = 0
                else:
                    x_src_norm = x_norm ** (1/7)
            else:
                x_abs = -x_norm
                if x_abs < 1e-10:
                    x_src_norm = 0
                else:
                    x_src_norm = -(x_abs ** (1/7))
            if width > 1:
                x_src = int(round(x_src_norm * (width - 1)))
            else:
                x_src = 0
            y_src = y
            if 0 <= x_src < width and 0 <= y_src < height:
                result[y][x] = pixels[y_src][x_src]
    return result

def main():
    try:
        tx, ty = 50, 30
        angle = 45
        print("Чтение PNG изображения...")
        width, height, original_pixels = read_png("садомазо.png")
        print(f"Размер: {width}x{height}")
        print("\n1. Применение аффинного преобразования (перенос + поворот)...")
        affine_result = affine_transform(original_pixels, tx, ty, angle)
        write_ppm("affine_transformed.ppm", width, height, affine_result)
        print("   -> Сохранено в 'affine_transformed.ppm'")
        print("\n2. Восстановление изображения обратным преобразованием...")
        restored_result = inverse_affine_transform(affine_result, tx, ty, angle)
        write_ppm("restored.ppm", width, height, restored_result)
        print("   -> Сохранено в 'restored.ppm'")
        print("\n3. Применение функционального преобразования (i = x'^7)...")
        poly_result = polynomial_transform(original_pixels)
        write_ppm("polynomial_transformed.ppm", width, height, poly_result)
        print("   -> Сохранено в 'polynomial_transformed.ppm'")
        print("\nВсе преобразования успешно выполнены!")
        print(f"Созданы файлы PPM P3 для изображения размером {width}x{height}")
    except FileNotFoundError:
        print("Ошибка: Файл 'input.png' не найден.")
        print("Убедитесь, что файл находится в той же папке.")
    except ImportError:
        print("Ошибка: Не удалось импортировать модуль PIL.")
        print("Установите библиотеку Pillow: pip install Pillow")
    except Exception as e:
        print(f"Произошла ошибка: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()