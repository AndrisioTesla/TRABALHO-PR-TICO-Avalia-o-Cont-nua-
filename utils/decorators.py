import functools
from utils.logger import log

def log_execution(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        log.info(f"Executando {func.__name__}")
        return func(*args, **kwargs)
    return wrapper