#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Демонстрация многопроцессорности (multiprocessing) и конкурентности (concurrent)
в Python.

Рассматриваются:
- multiprocessing.Process
- multiprocessing.Pool, Manager, Queue
- concurrent.futures.ThreadPoolExecutor, ProcessPoolExecutor, Future
- Сравнение производительности на CPU‑bound и I/O‑bound задачах
"""

import os
import time
import multiprocessing as mp
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor, as_completed


# ---------------------------- 1. Класс Process ----------------------------
def worker_process(name, seconds):
    """Функция, выполняемая в отдельном процессе."""
    pid = os.getpid()
    print(f"[Process {name}] Запущен с PID {pid}, спит {seconds} сек.")
    time.sleep(seconds)
    print(f"[Process {name}] Завершён.")


def demo_process():
    """Демонстрация создания и запуска процессов через класс Process."""
    print("\n=== 1. Класс Process ===")
    processes = []
    for i in range(3):
        p = mp.Process(target=worker_process, args=(f"Proc-{i}", 1))
        processes.append(p)
        p.start()

    for p in processes:
        p.join()
    print("Все процессы завершены.")


# ---------------------------- 2. Классы Pool, Manager, Queue ----------------------------
def cpu_bound_task(x):
    """Имитация CPU‑нагруженной операции (возведение в квадрат с задержкой)."""
    time.sleep(0.1)  # имитация вычислений
    return x * x


def producer(queue, data):
    """Помещает данные в очередь."""
    for item in data:
        queue.put(item)
        print(f"[Producer] Отправлено: {item}")
    queue.put(None)  # сигнал окончания


def consumer(queue, result_list):
    """Извлекает данные из очереди и обрабатывает."""
    while True:
        item = queue.get()
        if item is None:
            break
        result = item * 2
        result_list.append(result)
        print(f"[Consumer] Обработано {item} -> {result}")


def demo_pool_manager_queue():
    """Демонстрация Pool, Manager, Queue."""
    print("\n=== 2. Pool, Manager, Queue ===")

    # 2.1. Pool — пул процессов для параллельного выполнения CPU‑bound задач
    print("\n--- 2.1. Pool (пул процессов) ---")
    with mp.Pool(processes=4) as pool:
        numbers = list(range(10))
        results = pool.map(cpu_bound_task, numbers)
        print(f"Исходные числа: {numbers}")
        print(f"Результаты (квадраты): {results}")

    # 2.2. Manager и Queue — обмен данными между процессами
    print("\n--- 2.2. Manager и Queue (обмен данными) ---")
    with mp.Manager() as manager:
        queue = manager.Queue()
        result_list = manager.list()

        prod = mp.Process(target=producer, args=(queue, [1, 2, 3, 4, 5]))
        cons = mp.Process(target=consumer, args=(queue, result_list))

        prod.start()
        cons.start()

        prod.join()
        cons.join()

        print(f"Итоговый список результатов: {list(result_list)}")


# ---------------------------- 3. Future, ThreadPoolExecutor, ProcessPoolExecutor ----------------------------
def io_bound_task(name, delay):
    """Имитация I/O‑операции (например, сетевой запрос)."""
    print(f"[{name}] Начинаю I/O на {delay} сек... (поток/процесс {os.getpid()})")
    time.sleep(delay)
    print(f"[{name}] Завершил I/O.")
    return f"Результат {name}"

def cpu_bound_task_with_delay(x):
    """CPU‑нагруженная задача с искусственной задержкой."""
    time.sleep(0.05)  # имитация вычислений
    return x * x

def demo_futures_executors():
    """Демонстрация ThreadPoolExecutor, ProcessPoolExecutor и объектов Future."""
    print("\n=== 3. Future, ThreadPoolExecutor, ProcessPoolExecutor ===")

    # 3.1. ThreadPoolExecutor для I/O‑bound задач
    print("\n--- 3.1. ThreadPoolExecutor (I/O‑bound) ---")
    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = []
        for i in range(5):
            future = executor.submit(io_bound_task, f"IO-{i}", 1)
            futures.append(future)

        # Обработка результатов по мере завершения
        for future in as_completed(futures):
            print(f"Получен результат: {future.result()}")

    # 3.2. ProcessPoolExecutor для CPU‑bound задач
    print("\n--- 3.2. ProcessPoolExecutor (CPU‑bound) ---")
    with ProcessPoolExecutor(max_workers=4) as executor:
        numbers = list(range(10))
        # map возвращает итератор результатов
        results = list(executor.map(cpu_bound_task_with_delay, numbers))
        print(f"Результаты CPU‑bound задач: {results}")

    # 3.3. Использование Future для получения результатов по мере готовности
    print("\n--- 3.3. Работа с Future (неблокирующий сбор результатов) ---")
    with ThreadPoolExecutor(max_workers=2) as executor:
        future1 = executor.submit(io_bound_task, "Async-1", 2)
        future2 = executor.submit(io_bound_task, "Async-2", 1)

        # Можно выполнять другую работу, пока задачи выполняются
        print("Ожидание завершения задач...")
        print(f"Результат future1: {future1.result()}")
        print(f"Результат future2: {future2.result()}")


# ---------------------------- 4. Сравнение подходов ----------------------------
def compare_approaches():
    """Сравнение времени выполнения CPU‑bound и I/O‑bound задач разными способами."""
    print("\n=== 4. Сравнение производительности ===")

    # Параметры
    num_tasks = 20

    # CPU‑bound задача (возведение в квадрат с имитацией вычислений)
    def cpu_task(x):
        time.sleep(0.02)
        return x * x

    # I/O‑bound задача (имитация ожидания)
    def io_task(x):
        time.sleep(0.05)
        return x

    # Последовательное выполнение
    start = time.time()
    results_seq = [cpu_task(i) for i in range(num_tasks)]
    seq_time = time.time() - start
    print(f"CPU‑bound, последовательно: {seq_time:.2f} сек")

    # ThreadPoolExecutor для CPU‑bound (потоки не дадут выигрыша из-за GIL)
    with ThreadPoolExecutor(max_workers=4) as executor:
        start = time.time()
        results_thread = list(executor.map(cpu_task, range(num_tasks)))
        thread_cpu_time = time.time() - start
    print(f"CPU‑bound, ThreadPoolExecutor: {thread_cpu_time:.2f} сек")

    # ProcessPoolExecutor для CPU‑bound (реальный параллелизм)
    with ProcessPoolExecutor(max_workers=4) as executor:
        start = time.time()
        results_proc = list(executor.map(cpu_task, range(num_tasks)))
        proc_cpu_time = time.time() - start
    print(f"CPU‑bound, ProcessPoolExecutor: {proc_cpu_time:.2f} сек")

    # I/O‑bound: последовательно
    start = time.time()
    results_seq_io = [io_task(i) for i in range(num_tasks)]
    seq_io_time = time.time() - start
    print(f"\nI/O‑bound, последовательно: {seq_io_time:.2f} сек")

    # I/O‑bound: ThreadPoolExecutor (эффективно)
    with ThreadPoolExecutor(max_workers=10) as executor:
        start = time.time()
        results_thread_io = list(executor.map(io_task, range(num_tasks)))
        thread_io_time = time.time() - start
    print(f"I/O‑bound, ThreadPoolExecutor: {thread_io_time:.2f} сек")

    # I/O‑bound: ProcessPoolExecutor (избыточно, но возможно)
    with ProcessPoolExecutor(max_workers=4) as executor:
        start = time.time()
        results_proc_io = list(executor.map(io_task, range(num_tasks)))
        proc_io_time = time.time() - start
    print(f"I/O‑bound, ProcessPoolExecutor: {proc_io_time:.2f} сек")

    print("\nВыводы:")
    print("- CPU‑bound задачи выигрывают от многопроцессорности (ProcessPoolExecutor),")
    print("  тогда как потоки (ThreadPoolExecutor) не дают ускорения из-за GIL.")
    print("- I/O‑bound задачи эффективно распараллеливаются потоками (ThreadPoolExecutor),")
    print("  процессы же создают лишние накладные расходы.")


# ---------------------------- Главный блок ----------------------------
if __name__ == "__main__":
    # Для корректной работы multiprocessing на Windows все демонстрации
    # запускаются внутри защищённого блока.

    demo_process()
    demo_pool_manager_queue()
    demo_futures_executors()
    compare_approaches()

    print("\n=== Все демонстрации завершены ===")