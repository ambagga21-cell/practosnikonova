import os
import time
import random
from multiprocessing import Pool, cpu_count
from PIL import Image, ImageDraw


try:
    RESAMPLE_FILTER = Image.Resampling.LANCZOS
except AttributeError:
    RESAMPLE_FILTER = Image.LANCZOS  # для старых версий Pillow


INPUT_DIR = "images"
OUTPUT_DIR = "processed"
NUM_IMAGES = 12
IMAGE_SIZE = (1600, 1200)
TARGET_SIZE = (800, 600)


def create_test_images():
    """Создаёт тестовые изображения в папке images/"""
    os.makedirs(INPUT_DIR, exist_ok=True)
    print(f"генерируем {NUM_IMAGES} картинок...")

    for i in range(NUM_IMAGES):
        img = Image.new("RGB", IMAGE_SIZE, color=(random.randint(0, 255), random.randint(0, 255), random.randint(0, 255)))
        draw = ImageDraw.Draw(img)

        for _ in range(20):
            x1, y1 = random.randint(0, IMAGE_SIZE[0] - 1), random.randint(0, IMAGE_SIZE[1] - 1)
            x2, y2 = random.randint(x1, IMAGE_SIZE[0]), random.randint(y1, IMAGE_SIZE[1])
            color = (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255))
            shape = random.choice(["ellipse", "rectangle"])
            if shape == "ellipse":
                draw.ellipse([x1, y1, x2, y2], fill=color)
            else:
                draw.rectangle([x1, y1, x2, y2], fill=color)

        
        draw.text((50, 50), f"Test Image {i}", fill=(255, 255, 255))

        filepath = os.path.join(INPUT_DIR, f"img_{i}.jpg")
        img.save(filepath, "JPEG", quality=90)

    print("картинки созданы\n")


def process_image(filename):
    """
    Обрабатывает одно изображение:
    1. Поворот на 90 градусов по часовой стрелке
    2. Масштабирование до 800x600 (LANCZOS)
    3. Конвертация в оттенки серого
    4. Сохранение в processed/ с префиксом out_
    """
    input_path = os.path.join(INPUT_DIR, filename)
    output_path = os.path.join(OUTPUT_DIR, f"out_{filename}")

    with Image.open(input_path) as img:
        img = img.rotate(-90, expand=True)

        img = img.resize(TARGET_SIZE, RESAMPLE_FILTER)

        img = img.convert("L")

        img.save(output_path, "JPEG", quality=90)

    return filename


def sequential_processing(filenames):
    """Последовательная обработка изображений."""
    print("последовательная обработка...")

    start_time = time.time()
    for filename in filenames:
        process_image(filename)
    end_time = time.time()

    elapsed = end_time - start_time
    print(f"готово, время: {elapsed:.4f} сек\n")
    return elapsed


def parallel_processing(filenames):
    """Параллельная обработка изображений с помощью multiprocessing.Pool."""
    print(f"параллельная обработка (процессов: {cpu_count()})...")

    start_time = time.time()
    with Pool(processes=cpu_count()) as pool:
        pool.map(process_image, filenames)
    end_time = time.time()

    elapsed = end_time - start_time
    print(f"готово, время: {elapsed:.4f} сек\n")
    return elapsed


def main():
    create_test_images()

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    filenames = [f for f in sorted(os.listdir(INPUT_DIR)) if f.lower().endswith(".jpg")]
    print(f"найдено файлов: {len(filenames)}\n")

    if not filenames:
        print("Нет изображений для обработки.")
        return

    t_seq = sequential_processing(filenames)

    for f in os.listdir(OUTPUT_DIR):
        os.remove(os.path.join(OUTPUT_DIR, f))

    t_par = parallel_processing(filenames)

    print("итог:")
    print(f"  последовательно: {t_seq:.4f} сек")
    print(f"  параллельно:     {t_par:.4f} сек")
    if t_par > 0:
        speedup = t_seq / t_par
        print(f"  разница:         {speedup:.2f}x")


if __name__ == "__main__":
    main()
