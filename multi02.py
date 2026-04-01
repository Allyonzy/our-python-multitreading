from multiprocessing import Process
import os
import time

def info(title):
    """Выводит диагностику процесса: имя модуля, PID родителя/процесса"""
    print(f"\n{'='*50}")
    print(f"{title}")
    print(f"module name: {__name__}")
    print(f"parent process (PID): {os.getppid()}")
    print(f"process id (PID): {os.getpid()}")
    print(f"{'='*50}")

def f(name):
    """Функция для дочернего процесса — имитация ML задачи"""
    info('function f (дочерний процесс)')
    print(f'hello {name}!')
    time.sleep(1)  # Имитация обучения модели
    print(f"Задача '{name}' завершена в PID {os.getpid()}")

# Защита от рекурсии процессов
if __name__ == '__main__':
    info('main line (родительский процесс)')
    
    # Создание и запуск дочернего процесса
    p = Process(target=f, args=('Разработчик',))
    print(f"Создан процесс: {p}")
    
    p.start()   # Запуск (новый процесс с отдельным PID!)
    p.join()    # Ожидание завершения
    
    print(f"\nГлавный процесс завершен (PID: {os.getpid()})")