#!/usr/bin/env python
# -*- coding: utf-8 -*-
from . import Test_qemu
from chibi_container.qemu import Qemu


class Test_qemu_no_drive( Qemu ):
    name = 'test_archlinux minimum'
    drives = [ 'no_exists_arch_min.qcow2' ]


class Test_qemu_when_no_have_drive( Test_qemu ):
    def setUp( self ):
        super().setUp()
        self.container = Test_qemu_no_drive

    def test_validate_should_raise_os_error( self ):
        with self.assertRaises( OSError ):
            self.container.validate_drives()
