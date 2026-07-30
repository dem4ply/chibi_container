import logging
from chibi.file import Chibi_path
from chibi_atlas import Chibi_atlas
from chibi_hybrid import Class_property, Chibi_hybrid
from chibi_container.liver import Liver
from chibi_container.snippets import build_share_folder
from chibi_command.qemu import Qemu_system_x86
from chibi_command.network.ss import SS
from chibi_container.qemu.snippets import (
    pid_comm_is_qemu, pid_is_live, Kill_kindness
)
from chibi_container.exceptions import Container_exists, Max_port_check


logger = logging.getLogger( "chibi_container.qemu.container" )


class Qemu( Liver ):
    memory = 2048
    create_iso = None
    drives = None
    cpu = None

    @Class_property
    def exists( cls ):
        if not cls.config:
            return False
        return True

    @Chibi_hybrid
    def provision( cls ):
        super().provision()

    @Chibi_hybrid
    def create( cls ):
        if cls.exists:
            raise Container_exists(
                "no se puede crear porque la maquina virtual existe" )
        command = cls.build_create_command()
        command.run()
        cls.create_config()

    @Chibi_hybrid
    def start( cls ):
        raise NotImplementedError

    @Chibi_hybrid
    def status( cls ):
        if not cls.exists:
            return False
        else:
            if cls.check_pid_status:
                is_pid_live = cls.pid_is_live
                return is_pid_live
            else:
                return False

    @Class_property
    def is_running( cls ):
        if cls.check_pid_status:
            is_pid_live = cls.pid_is_live
            return is_pid_live
        else:
            return False

    @Class_property
    def current_pid( cls ):
        if cls.pidfile_path.exists:
            pid = cls.pidfile_path.open().read()
        else:
            if cls.config.pid:
                return cls.config.pid
                # raise NotImplementedError( f"pid: {cls.config.pid}" )
            raise NotImplementedError( "no existe el archivo pidfile" )
        if pid == "":
            cls.pidfile_path.delete()
            raise NotImplementedError(
                "se elimino el pidfilae porque estaba vacio "
                "no se puede continuar" )
        return int( pid )

    @Chibi_hybrid
    def up( cls ):
        if not cls.config.pidfile:
            logger.info( "no hay pidfile en el config" )
        if cls.pidfile_path.exists:
            logger.info( "el pidfile de la maquina existe" )
            raise NotImplementedError
        else:
            if cls.pidfile_path.exists:
                cls.pidfile_path.delete()
            command = cls.build_up_command()
            if not hasattr( cls, '_ssh_port_on_command' ):
                raise NotImplementedError( "no se encontro un puerto ssh" )
            command.run()
            config = cls.config
            config.pidfile = cls.pidfile_path
            config.setdefault( 'ssh', Chibi_atlas() )
            config.ssh.port = cls._ssh_port_on_command
            if not cls.pidfile_path.exists:
                raise NotImplementedError(
                    f"no se creo el '{cls.pidfile_path}'" )
            config.pid = cls.current_pid
            # config.monitor = cls.monitor_sock
            if not cls.pidfile_path.exists:
                logger.error( "no se creo el pidfile" )
            if not cls.monitor_sock.exists:
                logger.error( "no se creo el socket para el monitor" )
            cls.write_config( config )

    @Chibi_hybrid
    def down( cls ):
        if cls.is_running:
            Kill_kindness( cls.current_pid )
        else:
            raise NotImplementedError

    @Class_property
    def share_folder( cls ):
        return build_share_folder()

    @Class_property
    def container_file( cls ):
        result = cls.share_folder + cls.name
        return result.replace_extensions( "yaml" )

    @Class_property
    def pidfile_path( cls ):
        result = cls.share_folder + cls.name
        return result.replace_extensions( "pid" )

    @Class_property
    def monitor_sock( cls ):
        result = cls.share_folder + cls.name
        return result.replace_extensions( "sock" )

    @Class_property
    def monitor_param( cls ):
        result = f"{cls.monitor_sock},server,nowait"
        return result

    @Class_property
    def config( cls ):
        raw = cls.container_file.open().read()
        if raw is not None:
            return cls.parse_config( raw )
        return raw

    @Chibi_hybrid
    def write_config( cls, config ):
        cls.container_file.open().write( config )

    @Chibi_hybrid
    def create_config( cls ):
        if cls.config:
            raise Exception( "la configuracion ya existe" )

        config = Chibi_atlas()
        config.name = cls.name
        config.memory = cls.memory
        if not cls.create_iso:
            logger.warning(
                "la maquina virtual '{cls}' no tiene tiene un "
                "iso para recontruir" )
        else:
            config.cdrom = cls.create_iso.inflate
        config.drives = []
        for drive in cls.drives:
            drive = Chibi_path( drive )
            config.drives.append( drive.inflate )

        return cls.container_file.open().write( config )

    @Chibi_hybrid
    def build_common_up_command( cls ):
        cls.validate_init_params()
        command = cls.qemu_command()
        if cls.cpu:
            command = command.smp( cls.cpu )
        command = command.memory( cls.memory )

        ssh_port = cls.get_forward_ssh_port()
        cls._ssh_port_on_command = ssh_port
        command.nic( f'user,hostfwd=tcp:127.0.0.1:{ssh_port}-:22' )

        for driver in cls.drives:
            command.drive( file=driver )
        return command

    @Chibi_hybrid
    def build_create_command( cls ):
        command = cls.build_common_up_command()
        command.cdrom( cls.create_iso )
        command.boot( 'd' )
        return command

    @Chibi_hybrid
    def build_up_command( cls ):
        command = cls.build_common_up_command()
        command.daemonize()
        command.pidfile( cls.pidfile_path )
        # command.monitor( cls.monitor_param )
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
        cls.validate_drives()

    @Chibi_hybrid
    def validate_drives( cls ):
        if not cls.drives:
            raise ValueError(
                "qemu nesesita almenos un driver en la lista de "
                f"{cls}.drivers" )
        for i, drive in enumerate( cls.drives ):
            if not isinstance( drive, Chibi_path ):
                drive = Chibi_path( drive )
                if not drive.exists:
                    raise OSError(
                        f"El drive {i}: {drive} no existe" )

    @Chibi_hybrid
    def get_forward_ssh_port( cls ):
        start_port = 2222
        max_tryies = 10
        for port in range( start_port, start_port + max_tryies ):
            if not SS.port_is_open( port ):
                return port
        raise Max_port_check(
            f"se hicieron {max_tryies} para buscar un puerto {start_port}" )

    @Chibi_hybrid
    def parse_config( cls, config ):
        config.setdefault( 'pidfile', None )
        return config

    @Chibi_hybrid
    def check_pid_status( cls ):
        if not cls.pidfile_path.exists:
            return False
        if cls.pidfile_path.exists:
            logger.info( "el pidfile de la maquina existe" )
        if cls.config.pidfile is None:
            logger.warning(
                f"el config '{cls.container_file}' no tiene pidfile" )
        elif cls.config.pidfile != cls.pidfile_path:
            raise NotImplementedError(
                "el pidfile de config y el pidfile son diferentes "
                f"{cls.config.pidfile} y {cls.pidfile_path}"
            )
        return True

    @Class_property
    def pid_is_live( cls ):
        pid = cls.current_pid
        if 'pid' not in cls.config:
            logger.warning(
                f"el config '{cls.container_file}' no tiene pid" )

        else:
            config_pid = cls.config.pid
            if config_pid != pid:
                raise NotImplementedError(
                    f"el pid de config: {config_pid} y el pid de "
                    f"'{cls.pidfile_path}' son diferentes" )
        logger.info( f"se leyo pid: {pid}" )
        if pid_comm_is_qemu( pid ):
            if pid_is_live( pid ):
                return True
            else:
                return False
        else:
            return False

    @Class_property
    def ssh_port( cls ):
        return cls.config.ssh.port
