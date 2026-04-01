from multiprocessing import Process
import os
import time

def f(name):
    """Функция, выполняемая в отдельном процессе"""
    print(f'hello {name} из процесса PID: {os.getpid()}')
    time.sleep(5)

if __name__ == '__main__':
    print(f"Главный процесс PID: {os.getpid()}")
    p = Process(target=f, args=('Разработчик',))  # Создание процесса
    p.start()     # Запуск процесса (новое ядро CPU!)
    p.join()      # Ожидание завершения
    print("Главный процесс завершен")