from pathlib import Path
from tempfile import NamedTemporaryFile


def check_paths(source, target):
    if source.resolve() == target.resolve():
        raise ValueError("нужны разные пути для ввода и вывода")
    if target.exists() and source.samefile(target):
        raise ValueError("выход совпадает с исходным файлом")


def save(target, writer):
    temp = None
    try:
        with NamedTemporaryFile(dir=target.parent, delete=False) as stream:
            temp = Path(stream.name)
            writer(stream)
        temp.replace(target)
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)
