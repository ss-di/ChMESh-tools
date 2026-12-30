# Скрипт запускается по первому клику ЛКМ пользователя по 1-му ученику.
# Далее сам проверяет окно ("Информация об учащемся"), заполняет УУД,
# смещает курсор вниз и кликает по следующим ученикам, пока не кончится список.
# ESC - остановить скрипт в любой момент
# Смещение курсора настраивается в CURSOR_STEP_Y

import time
import random
import ctypes
from ctypes import wintypes
import threading
import os

# ============ СИСТЕМНЫЕ ФУНКЦИИ И РАЗМЕР ЭКРАНА ============

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32

# Настройка типов для корректной работы с буфером обмена в 64-bit Windows
kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
kernel32.GlobalAlloc.restype = wintypes.HGLOBAL
kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
kernel32.GlobalLock.restype = ctypes.c_void_p
kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
kernel32.GlobalUnlock.restype = wintypes.BOOL
user32.GetClipboardData.argtypes = [wintypes.UINT]
user32.GetClipboardData.restype = wintypes.HANDLE
user32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]
user32.SetClipboardData.restype = wintypes.HANDLE
# Считываем разрешение основного экрана из ОС
SCREEN_WIDTH = user32.GetSystemMetrics(0)
SCREEN_HEIGHT = user32.GetSystemMetrics(1)



# --- НАСТРОЙКИ СМЕЩЕНИЯ И ПРОВЕРКИ ---
# Сдвиг курсора вниз после каждого ученика (в пикселях, ~2.5% от высоты экрана)
# ∨∨∨∨∨∨∨∨∨∨∨∨∨∨∨∨∨∨∨∨∨∨∨∨∨∨∨∨∨∨∨∨∨∨∨∨∨∨∨∨
CURSOR_STEP_Y = int(SCREEN_HEIGHT * 0.026)
# ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^



TARGET_PHRASE = "Информация об учащемся"   # Фраза-маркер нужного окна
# --- Настройки пауз и скорости (ОРИГИНАЛЬНЫЕ) ---
INITIAL_TABS = 3         # Сколько раз нажать Tab до кнопки открытия опросника
CLICK_WAIT = 0.6         # Пауза после клика ЛКМ (чтобы открылась карточка ученика)
OPEN_SURVEY_WAIT = 1.0   # Пауза после 3×Tab + Enter (чтобы успело открыться окно опросника)

KEY_DELAY = 0.02         # Оригинальная задержка между нажатиями клавиш
QUESTION_DELAY = 0.015   # Оригинальная задержка между вопросами

# --- Паузы ТОЛЬКО в конце ---
BEFORE_SAVE_WAIT = 0.5   # Пауза перед нажатием "Сохранить"
SAVE_WAIT = 2.2          # Ждём 2.2 сек, пока сохранятся данные, перед закрытием окна

# Последовательности с одинаковым итоговым сдвигом (гарантированное попадание на "Сохранить")
SEQUENCES = (
    (4, 6, 4, 5, 5, 6, 4, 6, 5, 4, 4),
    (4, 5, 5, 6, 4, 6, 5, 4, 5, 5, 4),
    (4, 6, 5, 4, 5, 5, 6, 4, 5, 5, 4),
    (4, 5, 5, 5, 6, 4, 6, 4, 5, 5, 4),
    (4, 6, 4, 6, 4, 5, 5, 5, 6, 4, 4),
    (4, 6, 5, 4, 5, 6, 5, 4, 6, 4, 4),
)

# Коды клавиш и событий Windows
VK_LBUTTON = 0x01
VK_TAB = 0x09
VK_RETURN = 0x0D
VK_CONTROL = 0x11
VK_ESCAPE = 0x1B
VK_A = 0x41
VK_C = 0x43

KEYEVENTF_KEYUP = 0x0002
MOUSEEVENTF_LEFTDOWN = 0x0002
MOUSEEVENTF_LEFTUP = 0x0004
CF_UNICODETEXT = 13

class POINT(ctypes.Structure):
    _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]

# ============ ЭКСТРЕННАЯ ОСТАНОВКА ============

def emergency_stop_watcher():
    """Следит за ручным нажатием Esc и мгновенно завершает скрипт"""
    while True:
        if user32.GetAsyncKeyState(VK_ESCAPE) & 0x8000:
            print("\n[ОСТАНОВКА] Нажата клавиша Esc.")
            os._exit(0)
        time.sleep(0.02)

threading.Thread(target=emergency_stop_watcher, daemon=True).start()

# ============ УПРАВЛЕНИЕ МЫШЬЮ, КЛАВИАТУРОЙ И БУФЕРОМ ============

def wait_for_left_click():
    """Ждёт первого клика ЛКМ от пользователя (нажатия и отпускания)"""
    while user32.GetAsyncKeyState(VK_LBUTTON) & 0x8000:
        time.sleep(0.01)

    while True:
        if user32.GetAsyncKeyState(VK_LBUTTON) & 0x8000:
            while user32.GetAsyncKeyState(VK_LBUTTON) & 0x8000:
                time.sleep(0.01)
            return
        time.sleep(0.01)

def left_click():
    """Делает программный клик ЛКМ"""
    user32.mouse_event(MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
    time.sleep(0.02)
    user32.mouse_event(MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)

def move_cursor_down(dy):
    """Сдвигает курсор вниз на dy пикселей"""
    pt = POINT()
    user32.GetCursorPos(ctypes.byref(pt))
    new_y = min(pt.y + dy, SCREEN_HEIGHT - 1)
    user32.SetCursorPos(pt.x, new_y)

def clear_clipboard():
    """Очищает буфер обмена, чтобы исключить ложное срабатывание старого текста"""
    if user32.OpenClipboard(None):
        user32.EmptyClipboard()
        user32.CloseClipboard()

def get_clipboard_text():
    """Читает текст из буфера обмена Windows"""
    text = ""
    if user32.OpenClipboard(None):
        try:
            handle = user32.GetClipboardData(CF_UNICODETEXT)
            if handle:
                ptr = kernel32.GlobalLock(handle)
                if ptr:
                    text = ctypes.wstring_at(ptr)
                    kernel32.GlobalUnlock(handle)
        finally:
            user32.CloseClipboard()
    return text

def copy_page_and_check():
    """Нажимает Ctrl+A, Ctrl+C и проверяет наличие фразы-маркера в буфере"""
    clear_clipboard()
    time.sleep(0.05)

    # Ctrl + A
    user32.keybd_event(VK_CONTROL, 0, 0, 0)
    time.sleep(0.02)
    user32.keybd_event(VK_A, 0, 0, 0)
    time.sleep(0.02)
    user32.keybd_event(VK_A, 0, KEYEVENTF_KEYUP, 0)
    user32.keybd_event(VK_CONTROL, 0, KEYEVENTF_KEYUP, 0)
    time.sleep(0.1)

    # Ctrl + C
    user32.keybd_event(VK_CONTROL, 0, 0, 0)
    time.sleep(0.02)
    user32.keybd_event(VK_C, 0, 0, 0)
    time.sleep(0.02)
    user32.keybd_event(VK_C, 0, KEYEVENTF_KEYUP, 0)
    user32.keybd_event(VK_CONTROL, 0, KEYEVENTF_KEYUP, 0)
    time.sleep(0.15)

    copied_text = get_clipboard_text()
    return TARGET_PHRASE.lower() in copied_text.lower()

def press_key(vk_code, custom_delay=None):
    user32.keybd_event(vk_code, 0, 0, 0)
    time.sleep(0.01)
    user32.keybd_event(vk_code, 0, KEYEVENTF_KEYUP, 0)
    time.sleep(custom_delay if custom_delay is not None else KEY_DELAY)

def do_tabs_and_enter(n):
    for _ in range(n):
        press_key(VK_TAB)
    press_key(VK_RETURN)

# ============ ОСНОВНОЙ БЛОК ============

def run_test():
    seq = random.choice(SEQUENCES)
    print(f"Старт заполнения! Последовательность: {seq}")

    # 0) Открываем опросник (3×Tab + Enter) и ждём прогрузки
    do_tabs_and_enter(INITIAL_TABS)
    time.sleep(OPEN_SURVEY_WAIT)

    # 1) Оригинальное заполнение: 10 вопросов
    for i in range(10):
        do_tabs_and_enter(seq[i])
        time.sleep(QUESTION_DELAY)

    # 2) Финальный выбор (11-й элемент) + сдвиг на кнопку "Сохранить" (делаем 3 Tab)
    last_val = seq[10]
    tabs_for_11th = last_val - 1
    do_tabs_and_enter(tabs_for_11th)

    # 3) Пауза ПЕРЕД финальным нажатием Enter (фокус уже на "Сохранить")
    print(f"Финал на '{last_val}' (сделано {tabs_for_11th}×Tab) -> жду {BEFORE_SAVE_WAIT} сек и жму Enter...")
    time.sleep(BEFORE_SAVE_WAIT)
    press_key(VK_RETURN)

    # 4) Ждём сохранения, затем закрываем окно через 1 Tab + 1 Enter
    print(f"Жду {SAVE_WAIT} сек для сохранения...")
    time.sleep(SAVE_WAIT)
    print("Закрываю окно (1×Tab + Enter)...")
    do_tabs_and_enter(1)
    time.sleep(0.4)  # Небольшая пауза, чтобы окно успело закрыться перед следующим кликом

# ============ ЗАПУСК ============

print(f"Разрешение экрана: {SCREEN_WIDTH}x{SCREEN_HEIGHT} | Шаг смещения вниз: {CURSOR_STEP_Y} px")
print("Кликните ЛКМ по ПЕРВОМУ ученику, чтобы запустить цикл... (Выход в любой момент — Esc)")

wait_for_left_click()
time.sleep(CLICK_WAIT)

student_num = 1
while True:
    print(f"\n--- Ученик #{student_num} ---")

    # Для 1-го ученика клик уже сделал пользователь; для 2-го и далее кликает сам скрипт
    if student_num > 1:
        left_click()
        time.sleep(CLICK_WAIT)

    if copy_page_and_check():
        print(f"[ОК] Найдена фраза '{TARGET_PHRASE}'. Запускаю заполнение...")
        run_test()
        move_cursor_down(CURSOR_STEP_Y)
        student_num += 1
    else:
        print(f"[СТОП] Фраза '{TARGET_PHRASE}' не найдена в буфере. Список закончился или открыто не то окно.")
        break

print("Работа скрипта завершена.")
