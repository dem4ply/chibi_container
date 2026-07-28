import logging
import sys

from chibi.config import default_file_load
from chibi.file import Chibi_path
from chibi_argsparser.common import Chibi_args
from chibi_command import Command
from rich import box
from rich.console import Console
from rich.table import Table

from chibi_container.config import configuration
from chibi_container.exceptions import Not_found
from chibi_container.qemu.container import Qemu


# from chibi_argsparser import Chibi_args

"""
from rich.color import Color
from rich.console import Console, ConsoleOptions, Group,
from rich.console import RenderableType, RenderResult
from rich.markdown import Markdown
from rich.measure import Measurement
from rich.pretty import Pretty
from rich.segment import Segment
from rich.style import Style
from rich.syntax import Syntax
from rich.table import Table
from rich.text import Text
"""


logger = logging.getLogger( 'chibi_container.cli' )
console = Console()


def build_args():
    parser = Chibi_args(
        "maneja contenedores de lxc, liver( ssh ) y qemu" )
    parser.command.set_as_subparser()
    parser.command.list.help = "lista los contenedores"
    parser.command.up.help = "inicia el contenedor"
    parser.command.up.container.help = "nombre del contenedor"
    parser.command.up.container.required = True

    parser.command.down.help = "apaga un contenedor"
    parser.command.down.container.help = "nombre del contenedor"
    parser.command.down.container.required = True

    parser.command.provision.help = "provsiona el contenedor"
    parser.command.provision.container.help = "nombre del contenedor"
    parser.command.provision.container.required = True

    parser.command.print.help = "imprime las configuraciones del contenedor"
    parser.command.print.container.help = "nombre del contenedor"
    parser.command.print.container.required = True

    parser.command.ping.help = "hace un ping al contenedor"
    parser.command.ping.container.help = "nombre del contenedor"
    parser.command.ping.container.required = True

    parser.command.attach.help = "hace un attach al contenedor"
    parser.command.attach.container.help = "nombre del contenedor"
    parser.command.attach.container.required = True

    parser.command.run.help = "ejecuta un comando"
    parser.command.run.container.help = "nombre del contenedor"
    parser.command.run.container.required = True
    parser.command.run.str_command.help = "commando a ejecutar"
    parser.command.run.str_command.required = True

    return parser()


def validate_config():
    location = configuration.chibi_container.qemu.default.drives.location
    if not location or not isinstance( location, Chibi_path ):
        raise NotImplementedError(
            "configuration.chibi_container.qemu.default.drives.location "
            "no es un chibi path, "
            f"{configuration.chibi_container.qemu.default.drives.locatio}" )


def run_list( args=None ):
    containers = configuration.chibi_containers.containers
    # print( "qemu" )
    # print("Hola [bold magenta]mundo[/bold magenta]!")
    # table = Table(title="Ejemplo Rich")
    # table.add_column("Lenguaje")
    # table.add_column("Mensaje")
    # table.add_row("Python", "Hola Mundo")
    # console.print( "[bold]tabla_nombre[/bold]" )
    # console.rule( style="white" )

    table = Table(
        show_edge=False,
        show_header=True,
        expand=False,
        row_styles=["none", "dim"],
        box=box.SIMPLE,
    )

    table.add_column( "Name" )
    table.add_column( "status" )
    table.add_column()

    # table.add_row("elem1", "elem2", "elem3")
    # table.add_row("elem4", "elem5", "elem6")

    for name, container in containers.items():
        if issubclass( container, Qemu ):
            status = container.status()
            if status:
                status = "live"
            else:
                status = "dead"
            table.add_row( name, status, str( container ) )
            # print( container )
    console.print( table )


def get_container( name ):
    containers = configuration.chibi_containers.containers
    if name not in containers:
        console.print( f"no se encontro '{name}'" )
        run_list()
        raise Not_found( name )
    container = containers[ name ]
    return container


def run_up( args ):
    name = args.container
    container = get_container( name )
    if container.exists:
        if container.is_running:
            logger.warning( "contenedor esta sinedo ejecutado" )
        else:
            container.up()
    else:
        logger.info( "El contenedor no existe, se inicia su creacion" )
        container.validate_init_params()
        container.validate_drives()
        logger.info( "Los drives existen" )
        if not container.config:
            container.create_config()
        logger.info( f"{container.container_file}" )
        raise NotImplementedError( "no exists" )


def run_down( args ):
    name = args.container
    container = get_container( name )
    if container.exists:
        if container.is_running:
            container.down()
        else:
            logger.info( f"el contenedor {name} no esta ejecutandose" )
    else:
        raise NotImplementedError( "down pero contenedor no existe" )


def run_provision( args ):
    name = args.container
    container = get_container( name )
    if container.exists:
        if container.is_running:
            container.provision()
            container.run_scripts( container.provision_scripts )
        else:
            logger.info( f"el contenedor {name} no esta ejecutandose" )


def run_print( args ):
    name = args.container
    container = get_container( name )
    console.print( container.container_file )
    console.print( container.config )


def run_commmand( args ):
    name = args.container
    command = Command( args.str_command )
    container = get_container( name )
    attach = container.attach()
    attach.append( command )
    attach.run()


def run_ping( args ):
    name = args.container
    container = get_container( name )
    ssh_test = container.ssh.set_to_test().run()
    console.print( f"ssh connection: {bool( ssh_test )}" )
    # console.print(  vars( ssh_test ) )
    # console.print( container.ping() )


def run_attach( args ):
    name = args.container
    container = get_container( name )
    container.attach().run()


def main():
    default_file_load( 'chibi_containers.py', touch=True )
    args = build_args()
    validate_config()
    if args.command.list:
        run_list( args )
    elif args.command.up:
        run_up( args )
    elif args.command.down:
        run_down( args )
    elif args.command.provision:
        run_provision( args )
    elif args.command.print:
        run_print( args )
    elif args.command.ping:
        run_ping( args )
    elif args.command.attach:
        run_attach( args )
    elif args.command.run:
        run_commmand( args )
    else:
        raise NotImplementedError( f"{args}" )
    return 0


if __name__ == "__main__":
    sys.exit( main() )  # pragma: no cover
