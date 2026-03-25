# -*- coding: utf-8 -*-
import logging
from .container import Container
from chibi_command.ssh import Ssh
from chibi_hybrid import Class_property
from chibi_command.common import Ping
from chibi_hybrid import Chibi_hybrid


logger = logging.getLogger( 'chibi_container.liver' )


class Liver( Container ):
    user = 'root'
    host = 'localhost'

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

    @classmethod
    def attach( cls ):
        return cls.ssh.run()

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
        return Ssh( user=cls.user, host=cls.host )

    @ssh.instance
    def ssh( self ):
        return Ssh(
            user=self.user, host=self.host,
            identity_file=self.identity_file )
