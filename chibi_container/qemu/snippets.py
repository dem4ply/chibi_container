import os
import signal
from chibi.file import Chibi_path


def read_pid_comm( pid ):
    comm_path = Chibi_path( f"/proc/{pid}/comm" )
    comm_path.raise_not_exists()
    comm = comm_path.open().read().strip()
    return comm


def pid_comm_is_qemu( pid ):
    try:
        comm = read_pid_comm( pid )
    except FileNotFoundError:
        return False
    return comm.startswith( "qemu-system-x86" )


def pid_is_live( pid ):
    try:
        os.kill( pid, 0 )
    except ProcessLookupError:
        return False
    except PermissionError:
        return True  # Existe, aunque no podamos controlarlo
    else:
        return True


def Kill_kindness( pid ):
    os.kill( pid, signal.SIGTERM )
