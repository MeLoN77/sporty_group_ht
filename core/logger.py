from datetime import datetime
import inspect
import logging
import os
from os.path import abspath, dirname, join

from colorlog import ColoredFormatter


def _setup_logger() -> logging.Logger:
    """Configure and return a named logger with console and file handlers."""
    logger = logging.getLogger("sporty_qa")

    if logger.handlers:
        return logger

    _env_log_lvl = os.environ.get("LOGLEVEL", "").lower()
    level_map = {
        "debug": logging.DEBUG,
        "info": logging.INFO,
        "warning": logging.WARNING,
        "warn": logging.WARNING,
        "error": logging.ERROR,
        "critical": logging.CRITICAL,
    }
    set_log_lvl = level_map.get(_env_log_lvl, logging.DEBUG)

    console_formatter = ColoredFormatter(
        "%(log_color)s[%(asctime)s] %(levelname)-8s%(reset)s %(log_color)s%(message)s",
        datefmt="%H:%M:%S",
        reset=True,
        log_colors={
            "DEBUG": "cyan",
            "INFO": "green",
            "WARNING": "yellow",
            "ERROR": "red",
            "CRITICAL": "red,bg_white",
        },
    )
    file_formatter = logging.Formatter(
        "[%(asctime)s] %(levelname)-8s %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    _today_date = datetime.now().strftime("%d_%m_%Y")
    _root_folder = dirname(dirname(abspath(__file__)))
    log_folder = join(_root_folder, "logs", _today_date)
    os.makedirs(log_folder, exist_ok=True)

    log_file = join(log_folder, "log_file.log")

    file_handler = logging.FileHandler(log_file, mode="a", encoding="utf-8")
    file_handler.setFormatter(file_formatter)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(console_formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    logger.setLevel(set_log_lvl)

    return logger


class Logger:
    def __init__(self) -> None:
        self._logger = _setup_logger()

    @property
    def _caller_info(self) -> tuple[str, int]:
        """Return (filename, lineno) of the caller two frames up the stack."""
        caller_frame = inspect.stack()[2]
        filename = os.path.basename(caller_frame.filename)
        return filename, caller_frame.lineno

    def debug(self, msg: str, separator: bool = False) -> None:
        if separator:
            self._logger.debug("-" * 60)
        filename, lineno = self._caller_info
        self._logger.debug(f"[{filename}::{lineno}] {msg}")

    def info(self, msg: str, separator: bool = False) -> None:
        if separator:
            self._logger.info("-" * 60)
        filename, lineno = self._caller_info
        self._logger.info(f"[{filename}::{lineno}] {msg}")

    def warning(self, msg: str, separator: bool = True) -> None:
        if separator:
            self._logger.warning("#" * 60)
        filename, lineno = self._caller_info
        self._logger.warning(f"[{filename}::{lineno}] {msg}")
        if separator:
            self._logger.warning("#" * 60)

    def error(self, msg: str, separator: bool = True) -> None:
        if separator:
            self._logger.error("#" * 60)
        filename, lineno = self._caller_info
        self._logger.error(f"[{filename}::{lineno}] {msg}")
        if separator:
            self._logger.error("#" * 60)

    def critical(self, msg: str, separator: bool = True) -> None:
        if separator:
            self._logger.critical("#" * 60)
        filename, lineno = self._caller_info
        self._logger.critical(f"[{filename}::{lineno}] {msg}")
        if separator:
            self._logger.critical("#" * 60)


logs = Logger()
