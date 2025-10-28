import ffmpeg
import time
import os
from pathlib import Path


def setup_folders():
    """Создает необходимые папки, если они не существуют"""
    Path("video").mkdir(exist_ok=True)
    Path("gif").mkdir(exist_ok=True)


def get_user_preferences():
    """Запрашивает настройки у пользователя"""
    print("\n🎬 Ввод настроек преобразования видео в GIF")
    
    while True:
        try:
            fps = int(input("Частота кадров (FPS) [рекомендуется 5-24]: ") or "8")
            if fps < 25:
                break
            else:
                print("❌ Ошибка: число кадров более 24")

        except ValueError:
            print("❌ Ошибка: некорректное значение частоты кадров")

    while True:
        try:
            scale = input("Ширина GIF в пикселях (оставьте пустым для авто): ")
            scale = int(scale) if scale.strip() else None
            break

        except ValueError:
            print("❌ Ошибка: некорректное значение ширины GIF")

    return fps, scale


def find_video_files():
    """Находит все видеофайлы в папке"""

    video_extensions = ('.mp4', '.MP4', '.mov', '.MOV', '.avi', '.AVI')
    video_files = [f for f in os.listdir("video") if f.endswith(video_extensions)]
    
    if not video_files:
        print("❌ В папке 'video' не найдено видеофайлов")
        print("Доступные форматы: MP4, MOV, AVI")
        return []
    
    return video_files

def convert_video_to_gif(file, fps, scale):
    """Конвертирует один видеофайл в GIF"""

    try:
        file_name = Path(file).stem
        gif_file = f"{file_name}.gif"
        input_path = f"video/{file}"
        output_path = f"gif/{gif_file}"
        
        print(f"🔄 Обрабатываю: {file} -> {gif_file}")
        
        stream = ffmpeg.input(input_path)
        
        # Применяем фильтры
        stream = ffmpeg.filter(stream, "fps", fps=fps)
        
        if scale:
            stream = ffmpeg.filter(stream, "scale", scale, -1)

        stream = ffmpeg.output(stream, output_path)
        
        ffmpeg.run(stream, overwrite_output=True, capture_stdout=False, capture_stderr=False)
        print(f"✅ Успешно: {gif_file}")
        return True
        
    except ffmpeg.Error as e:
        print(f"❌ Ошибка FFmpeg при обработке {file}:")
        print(f"   Стандартный вывод: {e.stdout.decode('utf-8') if e.stdout else 'Нет'}")
        print(f"   Ошибка вывода: {e.stderr.decode('utf-8') if e.stderr else 'Нет'}")
        return False
    except Exception as e:
        print(f"❌ Неожиданная ошибка с {file}: {e}")
        return False
    

def show_progress(files, successful, failed):
    """Показывает итоги обработки"""

    print("\n" + "="*100)
    print("📊 РЕЗУЛЬТАТЫ КОНВЕРТАЦИИ:")
    print(f"📁 Всего файлов: {len(files)}")
    print(f"✅ Успешно: {successful}")
    print(f"❌ Ошибок: {failed}")
    print(f"📁 Папка с результатами: {os.path.abspath('gif')}")


def video_to_gif():
    """Основная функция конвертации"""
    
    setup_folders()
    video_files = find_video_files()
    if not video_files:
        return
    
    title_text = "🎥 Конвертер видео в GIF"
    print("="*(len(title_text) + 5))
    print(f"= {title_text} =")
    print("="*(len(title_text) + 5))
    
    fps, scale = get_user_preferences()
    if fps is None:
        return
    
    # Показываем информацию о файлах
    total_size = sum(os.path.getsize(f"video/{f}") for f in video_files)
    total_size_mb = total_size / (1024 * 1024)
    
    print(f"\n📁 Найдено файлов: {len(video_files)}")
    print(f"💾 Общий размер: {total_size_mb:.1f} MB")
    
    for i, file in enumerate(video_files, 1):
        file_size = os.path.getsize(f"video/{file}")
        size_mb = file_size / (1024 * 1024)
        print(f"  {i}. {file} ({size_mb:.1f} MB)")
    
    # Подтверждение
    print(f"\n⚙️  Настройки: {fps} FPS, ширина: {'авто' if scale is None else f'{scale}px'}")
    confirm = input(f"⚠️  Начать конвертацию? (y/n): ").lower().strip()
    
    if confirm != 'y':
        print("❌ Отменено пользователем")
        return
    
    # Обработка с таймером
    successful = 0
    failed = 0
    
    print("\n🔄 Начинаю конвертацию...")
    print("-" * 50)
    
    start_time = time.time()
    
    for i, file in enumerate(video_files, 1):
        print(f"\n📦 [{i}/{len(video_files)}] Обрабатываю: {file}")
        file_start = time.time()
        
        if convert_video_to_gif(file, fps, scale):
            successful += 1
            file_time = time.time() - file_start
            print(f"   ⏱️  Завершено за {file_time:.1f} сек")
        else:
            failed += 1
    
    total_time = time.time() - start_time
    
    # Показываем результаты
    show_progress(video_files, successful, failed)
    print(f"⏰ Общее время обработки: {total_time:.1f} секунд")

    
def main():

    try:
        video_to_gif()
    except KeyboardInterrupt:
        print("\n\n❌ Программа прервана пользователем")
    except Exception as e:
        print(f"\n💥 Критическая ошибка: {e}")
    finally:
        input("\nНажмите Enter для выхода...")


if __name__ == "__main__":

    main()