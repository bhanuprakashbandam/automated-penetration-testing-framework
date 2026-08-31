from modules.network_recon.logger import Logger


class LoggerAdapter:
    """
    Standard logger adapter for core architecture.
    """

    def __init__(self):
        self._logger = Logger()

    def info(self, msg: str):
        self._logger.info(msg)

    def warning(self, msg: str):
        self._logger.warning(msg)

    def error(self, msg: str):
        self._logger.error(msg)
