#!/usr/bin/env python
# -*- coding: utf-8 -*-
from chibi_command import Command

from . import Test_qemu
from chibi_container.qemu import Qemu
from chibi_container.qemu.unitests import patch_create_command


class Test_qemu_container( Qemu ):
    name = 'test_archlinux minimum'
    create_iso = 'archlinux.iso'
    drives = [ 'arch_min.qcow2' ]


class Test_qemu_params( Test_qemu ):
    def test_container_file_should_be_temp( self ):
        self.assertTrue(
            Test_qemu_container.container_file.startswith( self.home ) )

    def test_exists_should_be_false( self ):
        self.assertFalse( Test_qemu_container.exists )

    def test_container_file_should_be_yaml_file( self ):
        file = Test_qemu_container.container_file
        self.assertEqual( file.extension, ".yaml" )

    def test_pid_file_should_be_pid_extencion( self ):
        file = Test_qemu_container.pidfile_path
        self.assertEqual( file.extension, ".pid" )

    def test_monitor_sock_should_be_a_sock( self ):
        monitor = Test_qemu_container.monitor_sock
        self.assertEqual( monitor.extension, ".sock" )

    def test_monitor_param_should_end_with_server_nowait( self ):
        monitor = Test_qemu_container.monitor_param
        self.assertTrue( monitor.endswith( "server,nowait" ) )

    def test_config_should_open_file( self ):
        config = Test_qemu_container.config
        self.assertFalse( config )

    def test_build_command_should_return_a_command( self ):
        command = Test_qemu_container.build_create_command()
        self.assertIsInstance( command, Command )

    def test_build_common_command_should_return_a_command( self ):
        command = Test_qemu_container.build_common_up_command()
        self.assertIsInstance( command, Command )

    def test_build_up_command_should_return_a_command( self ):
        command = Test_qemu_container.build_up_command()
        self.assertIsInstance( command, Command )


class Test_qemu_config( Test_qemu ):
    def setUp( self ):
        super().setUp()
        self.container = Test_qemu_container
        self.container.validate_init_params()
        self.container.create_config()

    def test_config_should_have_pidfile_by_default( self ):
        self.assertIn( 'pidfile', self.container.config )
        self.assertFalse( self.container.config.pidfile )

    def test_can_write_new_configs( self ):
        config = self.container.config
        config.random_var = "algo"
        self.container.write_config( config )
        self.assertIn( 'random_var', self.container.config )
        self.assertIn( self.container.config.random_var, 'algo' )


class Test_qemu_create( Test_qemu ):
    @patch_create_command
    def test_creation_should_work( self, create ):
        Test_qemu_container.create()
        create.assert_called_once()
        self.assertTrue( Test_qemu_container.exists )
        config = Test_qemu_container.config
        self.assertTrue( config )


class Test_qemu_up( Test_qemu ):
    def setUp( self ):
        super().setUp()
        self.container = Test_qemu_container
        self.container.validate_init_params()
        self.container.create_config()

    @patch_create_command
    def test_up_should_add_pid_to_config( self, command_run ):
        command_run.side_effect = lambda: (
            self.container.pidfile_path.open().write( "9999999" ) )
        self.container.up()
        command_run.assert_called_once()
        config = self.container.config
        self.assertTrue( config )
        self.assertTrue( 'pid', config )
        self.assertTrue( 'pidfile', config )

        self.assertTrue( config.pid, 9999999 )
        self.assertTrue( config.pidfile, self.container.pidfile_path )

    @patch_create_command
    def test_up_should_add_ssh_port_into_config( self, command_run ):
        command_run.side_effect = lambda: (
            self.container.pidfile_path.open().write( "9999999" ) )
        self.container.up()
        command_run.assert_called_once()
        config = self.container.config
        self.assertTrue( config )
        self.assertIn( 'ssh', config )
        self.assertEqual(
            config.ssh.port, self.container._ssh_port_on_command )

    def test_commnad_up_should_add_pidfile( self ):
        command = Test_qemu_container.build_up_command()
        preview = command.preview()
        self.assertIn( '-pidfile', preview )
        # self.assertIn( '-monitor', preview )
        self.assertIn( '-daemonize', preview )
