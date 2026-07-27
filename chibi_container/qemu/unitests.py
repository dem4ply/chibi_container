from unittest.mock import patch
import functools
import logging


logger = logging.getLogger( 'chibi_container.qemu.unittests' )


def patch_create_command(
        func, target='chibi_container.qemu.container.Qemu_system_x86.run' ):
    """
    decorador para parchear el comando de qemu
    """

    @functools.wraps( func )
    def wrapper( *args, **kw ):
        patcher = patch( target )
        with patcher as mock:
            func( *args, mock, **kw )
    return wrapper
