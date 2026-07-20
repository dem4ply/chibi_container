from chibi.file import Chibi_path
from chibi_atlas import Chibi_atlas
from chibi_hybrid import Class_property, Chibi_hybrid
from chibi_container.liver import Liver
from chibi_container.snippets import build_share_folder
from chibi_command.qemu import Qemu_system_x86
from chibi_command.network.ss import SS


class Qemu( Liver ):
    memory = 2048
    create_iso = None
    drives = None

    @Class_property
    def exists( cls ):
        if not cls.config:
            return False
        return True

    def provision( self ):
        raise NotImplementedError

    @Chibi_hybrid
    def create( cls ):
        if cls.exists:
            raise Container_exists(
                "no se puede crear porque el contenedor existe" )
        command = cls.build_create_command()
        command.run()
        cls.create_config()

    def start( self ):
        raise NotImplementedError

    def up( self ):
        raise NotImplementedError

    @Class_property
    def container_file( cls ):
        folder = build_share_folder()
        result = folder + cls.name
        return result.replace_extensions( "yaml" )

    @Class_property
    def config( cls ):
        return cls.container_file.open().read()

    @Chibi_hybrid
    def create_config( cls ):
        if cls.config:
            raise Exception( "la configuracion ya existe" )

        config = Chibi_atlas()
        config.name = cls.name
        config.memory = cls.memory
        config.cdrom = cls.create_iso.inflate
        config.drives = []
        for drive in cls.drives:
            drive = Chibi_path( drive )
            config.drives.append( drive.inflate )

        return cls.container_file.open().write( config )

    @Chibi_hybrid
    def build_create_command( cls ):
        cls.validate_init_params()
        command = cls.qemu_command()
        command = command.memory( cls.memory )
        command.cdrom( cls.create_iso )
        command.boot( 'd' )
        ssh_port = cls.get_forward_ssh_port()
        command.nic( f'user,hostfwd=tcp:127.0.0.1:{ssh_port}-:22' )
        for driver in cls.drives:
            command.drive( file=driver )
        return command

    @Chibi_hybrid
    def qemu_command( cls ):
        return Qemu_system_x86

    @Chibi_hybrid
    def validate_init_params( cls ):
        if not cls.create_iso:
            raise ValueError(
                "qemu nesesita un iso para crear la maquina en "
                f"{cls}.create_iso" )
        if not isinstance( cls.create_iso, Chibi_path ):
            cls.create_iso = Chibi_path( cls.create_iso )
        cls.create_iso.raise_not_exists()

        if not cls.drives:
            raise ValueError(
                "qemu nesesita almenos un driver en la lista de "
                f"{cls}.drivers" )

    @Chibi_hybrid
    def get_forward_ssh_port( cls ):
        start_port = 2222
        max_tryies = 10;
        for port in range( start_port, start_port + max_tryies ):
            if not SS.port_is_open( port ):
                return port
        raise Max_port_check(
            f"se hicieron {max_tryies} para buscar un puerto {start_port}" )
