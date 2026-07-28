# -*- coding: utf-8 -*-
from chibi_atlas.chibi_atlas import Chibi_atlas_default


class Scripts_container( Chibi_atlas_default ):
    def __init__( self, default_factory=None, *args, **kw ):
        if default_factory is None:
            def _default_factory():
                return Scripts_container()
            default_factory = _default_factory
        super().__init__( default_factory=default_factory, *args, **kw )


class Provision_container( Chibi_atlas_default ):
    def __init__( self, default_factory=None, *args, **kw ):
        if default_factory is None:
            def _default_factory():
                return provision_container()
            default_factory = _default_factory
        super().__init__( default_factory=default_factory, *args, **kw )
