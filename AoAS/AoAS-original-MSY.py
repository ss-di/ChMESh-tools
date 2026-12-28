#этот вариант кода заполняет опросник рандомными ответами со значением не ниже ответа "часто"

# инструкция: выбираете ученика, заходите в опросник "оценка учебные умений"
# запускаете код, жмёте обратно в окошко этого опросника(кликаете)

# ждём — код сам заполнит 9 оставшихся вопросов +  закроет опросник

import time
import random
import pydirectinput
pydirectinput.PAUSE = 0.01

# --- Настройки ---
KEY_DELAY = 0.01
PRE_DELAY = 2# если не хватает времени на то чтобы кликать, установите сами подходящий таймер( мне 2 сек достаточно)
QUESTION_DELAY = 0.001
LOAD_WAIT = 2

#  Готовые последовательности табов (по 10 чисел в каждой):
#    первые 9 — вопросы 1–9, 10-е — финальный набор
SEQUENCES = [
    [4,6, 4, 5, 5, 6, 4, 6, 5, 4, 4],
    [4,5, 5, 6, 4, 6, 5, 4, 5, 6, 3],
    [4,5, 6, 4, 5, 5, 5, 6, 4, 5, 4],
    [4,6, 5, 4, 5, 5, 6, 4, 5, 6, 3],
    [4,5, 5, 5, 6, 4, 6, 4, 5, 5, 4],
    [4,6, 4 ,6 ,4 ,5 ,5 ,5, 6, 4, 4],
    [4,5, 5, 5, 6, 5, 4, 5, 5, 6, 3],
    [4,6, 5, 4, 5, 6, 5, 4, 6, 4, 4]
]

# ============ ВСПОМОГАТЕЛЬНЫЕ ============

def press_tab():
    pydirectinput.press('tab')
    time.sleep(KEY_DELAY)

def press_enter():
    pydirectinput.press('enter')
    time.sleep(KEY_DELAY)

def do_tabs_and_enter(n):
    for _ in range(n):
        press_tab()
    press_enter()

# ============ ОСНОВНОЙ БЛОК ============

def run_test():
    seq = random.choice(SEQUENCES)
    print("=" * 50)
    print(f"Выбрана последовательность: {seq}")
    print("=" * 50)


    # 1) 9 вопросов
    for i in range(10):
        tabs = seq[i]
        print(f"  Вопрос {i+1}: Tab×{tabs} + Enter")
        do_tabs_and_enter(tabs)
        time.sleep(QUESTION_DELAY)

    # 2) Финальный (10-й) набор
    final_tabs = seq[10]
    print(f"  Финальный набор (10-й): Tab×{final_tabs} + Enter")
    do_tabs_and_enter(final_tabs)

    # 3) Пауза на прогрузку
    print(f"   Ожидание {LOAD_WAIT} сек...")
    time.sleep(LOAD_WAIT)

    # 4) Закрытие: Tab×1 + Enter
    print("   Закрытие: Tab×1 + Enter")
    do_tabs_and_enter(1)

    print("\n Готово.")

# ============ ЗАПУСК ============

print(f"У вас {PRE_DELAY} сек, чтобы переключиться в браузер и нажать там 1 ответ- слово часто, дальше ждать...")
time.sleep(PRE_DELAY)

run_test()
