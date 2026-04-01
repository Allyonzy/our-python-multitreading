from multiprocessing import Manager, Process
import os


def worker(shared_list):
    """процесс пытается добавиться в глобальный список"""
    shared_list.append('item')  
    print(f"Worker PID {os.getpid()}: добавил 'item'")


if __name__ == "__main__":
    print(f"Запуск 5 процессов")
    
    with Manager() as manager:
        shared_list = manager.list()
        processes = [
            Process(target=worker, args=(shared_list,))  
            for i in range(5)
        ]
        # Запуск
        for p in processes:
            p.start()
        
        # Ожидание
        for p in processes:
            p.join()
        print(f"ИТОГ: {list(shared_list)}")  # Проблема решена