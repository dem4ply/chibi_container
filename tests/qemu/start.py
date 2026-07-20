#!/usr/bin/env python
# -*- coding: utf-8 -*-
import unittest
from unittest.mock import patch
from chibi_container import Container
from chibi_container.qemu import Qemu
from chibi.file.temp import Chibi_temp_path
from chibi_container.helper import Scripts_container
from chibi_command import Command


"""
qemu-system-x86_64 -enable-kvm -m 2048 -smp 4 -drive file=arch_min.qcow2,format=qcow2 -cdrom iso/archlive/out/archlinux-2026.07.16-x86_64.iso -nic user,hostfwd=tcp:127.0.0.1:2222-:22 -boot d
"""


class Test_qemu_container( Qemu ):
    name = 'test_archlinux minimum'
    create_iso = 'archlinux.iso'
    drives = [ 'arch_min.qcow2' ]


class Test_qemu( unittest.TestCase ):
    def setUp( self ):
        super().setUp()
        self._patch_configuration = patch(
            "chibi_container.qemu.container.build_share_folder" )
        self.config = self._patch_configuration.start()

        self.home = Chibi_temp_path()
        # self.config.chibi_container.home = self.home
        self.config.return_value = self.home

    def tearDown( self ):
        super().tearDown()
        self.config.stop()

class Test_qemu_params( Test_qemu ):
    def test_container_file_should_be_temp( self ):
        self.assertTrue(
            Test_qemu_container.container_file.startswith( self.home ) )

    def test_exists_should_be_false( self ):
        self.assertFalse( Test_qemu_container.exists )

    def test_container_file_should_be_yaml_file( self ):
        file = Test_qemu_container.container_file
        self.assertEqual( file.extension, ".yaml" )

    def test_config_should_open_file( self ):
        config = Test_qemu_container.config
        self.assertFalse( config )

    def test_build_command_should_return_a_command( self ):
        command = Test_qemu_container.build_create_command()
        self.assertIsInstance( command, Command )

class Test_qemu_create( Test_qemu ):
    def test_creation_should_work( self ):
        Test_qemu_container.create()
        self.assertTrue( Test_qemu_container.exists )
        config = Test_qemu_container.config
        self.assertTrue( config )
