"""End a command quietly when its reader stops reading."""

import signal


def exit_on_closed_pipe() -> None:
    """Let a closed pipe end the process, as it ends any other command.

    Python ignores the signal and raises instead, so `brain graph | head -1`
    printed a traceback under its answer. Only an entrypoint may call this: it
    changes the whole process. Windows has no such signal.
    """
    if hasattr(signal, "SIGPIPE"):
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)
