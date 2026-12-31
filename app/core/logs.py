"""What goes into the server log: ids, statuses, timings and error types.
Never questions, answers, document text or tokens."""
import logging


class NoQueryStrings(logging.Filter):
    """Uvicorn's access log would otherwise hold Google's sign-in code and admin email searches."""

    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.args, tuple) and len(record.args) == 5:  # client, method, path, version, status
            client, method, path, version, status = record.args
            record.args = (client, method, str(path).split("?")[0], version, status)
        return True


def setup_logging():
    log = logging.getLogger("docchat")
    if not log.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(levelname)s %(name)s %(message)s"))
        log.addHandler(handler)
        log.setLevel(logging.INFO)
        logging.getLogger("uvicorn.access").addFilter(NoQueryStrings())
