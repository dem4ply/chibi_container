# -*- coding: utf-8 -*-
import logging
from .container import Container
from chibi_command.ssh import Ssh
from chibi.file import Chibi_path
from chibi_command.rsync import Rsync
from chibi_hybrid import Class_property
from chibi_hybrid import Chibi_hybrid
from chibi_command.common import Ping
from chibi_donkey.donkey import Donkey
from chibi_container.snippets import prepare_scripts


logger = logging.getLogger( 'chibi_container.liver' )


class Liver( Container ):
    user = 'root'
    host = 'localhost'
    provision_target = "/tmp/provision_chibi_container"

    def __init__(
            self, *args, user=None, host=None, identity_file=None, **kw ):
        super().__init__( *args, **kw )
        if host is not None:
            self.host = host
        if user is not None:
            self.user = user
        if identity_file is not None:
            self.identity_file = identity_file
        else:
            self.identity_file = None

    @Chibi_hybrid
    def attach( cls ):
        return cls.ssh

    @attach.instancemethod
    def attach( self ):
        return self.ssh

    @Chibi_hybrid
    def status( cls ):
        result = cls.ping()
        logger.info( f"ping: {result}" )
        ssh_test = cls.ssh.set_to_test().run()
        logger.info( f"ssh: {ssh_test.return_code}" )
        return bool( result ) and bool( ssh_test )

    @status.instancemethod
    def status( self ):
        result = self.ping()
        logger.info( f"ping: {result}" )
        ssh_test = self.ssh.set_to_test().run()
        logger.info( f"ssh: {ssh_test.return_code}" )
        return bool( result ) and bool( ssh_test )

    @Chibi_hybrid
    def provision( cls ):
        missing = []
        for k, v in cls.missing_files.items():
            if v:
                for script_name in v:
                    msg = f"no existe el {k}: '{script_name}'"
                    missing.append( msg )
                    logger.error( msg )
                # raise NotImplementedError( f"faltan archivos de {k} {v}" )
        if missing:
            raise FileNotFoundError( missing[0] )
        user_host = f"{cls.user}@{cls.host}:"
        target = Chibi_path( cls.provision_target )

        donkey = Donkey( '/' )
        scripts = donkey.compress( cls.scripts )

        for new_name, script in scripts.items():
            if script.startswith( "/" ):
                full_target = f"{user_host}{target + new_name}"
            cls.sync( script, full_target )

        if cls.provision_folders:
            for provision_folder, path in cls.provision_folders.items():
                if not path.exists:
                    raise FileExistsError(
                        f"el provision folder '{provision_folder}' no existe en "
                        f"'{path}'"
                    )
                full_target = f"{user_host}{target + provision_folder }/"
                cls.sync( f"{path}/", full_target )

    @provision.instancemethod
    def provision( self ):
        raise NotImplementedError

    @classmethod
    def attach_script( cls, script, *args ):
        attach = cls.attach()
        """
        for k, v in cls.env_vars.items():
            attach.set_var( k, v )
        """
        command = prepare_scripts( script )
        attach.append( command )
        return attach.run()

    @Chibi_hybrid
    def run_scripts( cls, scripts=None ):
        if scripts is None:
            scripts = cls.scripts
        donkey = Donkey( '/' )
        scripts = donkey.compress( scripts )
        target = Chibi_path( cls.provision_target )

        for new_name, script in scripts.items():
            cls.attach_script( target + script )

    @run_scripts.instancemethod
    def run_scripts( self ):
        raise NotImplementedError

    @Chibi_hybrid
    def ping( cls ):
        return Ping().run( cls.host )

    @ping.instancemethod
    def ping( self ):
        return Ping().run( self.host )

    @property
    def is_ssh_setup( self ):
        return self._kw[ 'user' ] and self._kw[ 'ip' ]

    @Class_property
    def ssh( cls ):
        try:
            ssh_port = cls.ssh_port
        except AttributeError as e:
            if e.obj == cls:
                ssh_port = 22
            else:
                raise
        try:
            identity_file = cls.identity_file
        except AttributeError as e:
            if e.obj == cls:
                identity_file = None
            else:
                raise

        if ssh_port and ssh_port != 22:
            result = Ssh( user=cls.user, host=cls.host, port=ssh_port )
        else:
            result = Ssh( user=cls.user, host=cls.host )

        if identity_file is not None:
            result.identity_file = identity_file

        return result

    @ssh.instance
    def ssh( self ):
        return Ssh(
            user=self.user, host=self.host,
            identity_file=self.identity_file )

    @Class_property
    def rsync( cls ):
        result = Rsync.clone_dir().mkdir().human().verbose()
        result.exclude( 'venv' )
        result.ssh( cls.ssh )
        return result

    @rsync.instance
    def rsync( self ):
        result = Rsync.clone_dir().mkdir().human().verbose()
        result.exclude( 'venv' )
        result.ssh( self.ssh )
        return result

    @Chibi_hybrid
    def sync( cls, path, destiny ):
        rsync = cls.rsync
        rsync.run( path, destiny )
