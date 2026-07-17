# -*- coding: utf-8 -*-
from chibi_atlas import Chibi_atlas
from chibi.file import Chibi_path
from chibi_hybrid import Class_property
from chibi_donkey.donkey import Donkey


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

        cls.set_scripts( clsobj, containers )

        names = list( c.name for c in containers )
        equal_names = ( clsobj.name == name for name in names )
        if any( equal_names ):
            clsobj.name = clsobj.__name__

        return clsobj

    @classmethod
    def set_scripts( cls, cls_obj, containers ):
        containers_with_scripts = list(
            filter( lambda x: x.scripts, containers ) )

        scripts = Chibi_atlas()

        for container in containers_with_scripts:
            for k, v in container.scripts.items():
                if isinstance( v, dict ):
                    cls._inner_script( scripts[ k ], v )
                else:
                    scripts[ k ] = Chibi_path( v )

        if cls_obj.scripts:
            for k, v in cls_obj.scripts.items():
                if isinstance( v, dict ):
                    cls._inner_script( scripts[ k ], v )
                else:
                    scripts[ k ] = Chibi_path( v )
        cls_obj.scripts = scripts

    @classmethod
    def _inner_script( cls, current_scripts, v ):
        raise NotImplementedError( "no implementado" )

        """
        _scripts = (
            Chibi_path( s )
            for c in containers_with_scripts for s in c.scripts )
        _set_scripts = set()
        scripts = []
        for script in _scripts:
            if script not in _set_scripts:
                scripts.append( script )
                _set_scripts.add( script )

        if cls_obj.scripts:
            for script in cls_obj.scripts:
                script = Chibi_path( script )
                if script not in _set_scripts:
                    scripts.append( script )
                    _set_scripts.add( script )
            cls_obj.scripts = tuple( scripts )
        else:
            cls_obj.scripts = scripts
        """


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

    @classmethod
    def provision( self ):
        raise NotImplementedError( "esta madre es algo abstracto" )

    @Class_property
    def status_files( cls ):
        donkey = Donkey()
        scripts = donkey.compress( cls.scripts )
        scripts = { k: script.exists for k, script in scripts.items() }
        scripts = donkey.inflate( scripts )
        return Chibi_atlas( {
            'scripts': scripts,
        } )

    @Class_property
    def missing_files( cls ):
        status = cls.status_files
        result = Chibi_atlas()

        donkey = Donkey()
        scripts = donkey.compress( status )
        scripts = {
            k: not exists for k, exists in scripts.items() if not exists }
        scripts = donkey.inflate( scripts )
        return scripts

        for k, v in status.items():
            result[ k ] = {
                file: exists for file, exists in v.items() if not exists }
        return result
