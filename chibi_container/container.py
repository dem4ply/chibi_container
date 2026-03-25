# -*- coding: utf-8 -*-
from chibi.file import Chibi_path
from chibi_hybrid import Class_property

class Container_meta( type ):
    def __new__( cls, clsname, bases, clsdict ):
        clsobj = super().__new__( cls, clsname, bases, clsdict )

        """
        if isinstance( clsobj.provision_folders, dict ):
            for k, v in clsobj.provision_folders.items():
                clsobj.provision_folders[k] = Chibi_path( v )
        """

        containers = list(
            filter( lambda x: issubclass( x, Container ), bases ) )

        names = list( c.name for c in containers )
        equal_names = ( clsobj.name == name for name in names )
        if any( equal_names ):
            clsobj.name = clsobj.__name__

        return clsobj


class Container( metaclass=Container_meta ):
    name = "unsung"

    scripts = None
    status_scripts = None
    extra_hosts = None

    def __init__( self, *args, **kw ):
        self._args = args
        self._kw = kw

    @classmethod
    def attach( self ):
        raise NotImplementedError( "esta madre es algo abstracto" )

    @classmethod
    def status( self ):
        raise NotImplementedError( "esta madre es algo abstracto" )

    @classmethod
    def info( self ):
        raise NotImplementedError( "esta madre es algo abstracto" )
