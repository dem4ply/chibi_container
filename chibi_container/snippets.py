from chibi.config import configuration
from chibi.file import Chibi_path
from chibi_command.script import Bash, Python


def build_share_folder():
    # este env var apunto a /usr/local/share
    # share_data = Chibi_path( configuration.env_vars.XDG_DATA_DIRS )
    home_root = configuration.chibi_container.home
    if home_root and not isinstance( home_root, Chibi_path ):
        home_root = Chibi_path( home_root )
    share_data = None
    if not share_data:
        if not home_root:
            share_data = Chibi_path( '~/.share/local/chibi_container' )
        else:
            share_data = home_root + '.share/local/chibi_container'


    share_data += 'qemu'
    if not share_data.exists:
        share_data.mkdir()
    return share_data


def prepare_scripts( script ):
    script = Chibi_path( script )
    if script.extension == '.py':
        return Python( script )
    return Bash( script )
