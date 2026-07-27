#!/usr/bin/env python
# -*- coding: utf-8 -*-
import unittest
from unittest.mock import patch
from chibi.file.temp import Chibi_temp_path
from chibi_container.liver import Liver
from chibi_command.common import Ping
from chibi_command.ssh import Ssh


class Test_liver( Liver ):
    name = 'test_container_liver'
    user = 'cls_user'
    host = 'localhost'

    provision_scripts = [
        "some_scripts.sh"
    ]


class Test_liver_provision( Test_liver ):
    provision_scripts = [
        "some_scripts2.sh"
    ]


class Test_liver_class_level( unittest.TestCase ):
    def setUp( self ):
        pass

    @unittest.skip( "lento" )
    def test_status_should_run_ping( self ):
        result = Test_liver.status()
        self.assertIsInstance( result, bool )
        self.assertFalse( result )
        # self.assertLessEqual(
        #     result, 0.5, "El lag esta cabron con localhost" )

    @patch( 'chibi_command.ssh.Ssh.run' )
    def test_attach_should_not_run_ssh( self, run_mock ):
        Test_liver.attach()
        run_mock.assert_not_called()
        # run_mock.assert_called()
        # self.assertIsInstance( result, int )

    @patch( 'chibi_command.ssh.Ssh.run' )
    def test_attach_should_return_ssh_command( self, run_mock ):
        attach = Test_liver.attach()
        self.assertIsInstance( attach, Ssh )

    def test_user_should_be_cls_user( self ):
        self.assertEqual( Test_liver.user, "cls_user" )

    def test_host_should_be_instance_host( self ):
        self.assertEqual( Test_liver.host, "localhost" )

    def test_ssh_should_have_cls_user( self ):
        ssh = Test_liver.ssh
        self.assertEqual( ssh.user, "cls_user" )

    def test_ssh_should_have_cls_host( self ):
        ssh = Test_liver.ssh
        self.assertEqual( ssh.host, "localhost" )

    def test_liver_can_change_name( self ):
        self.assertEqual( Test_liver.name, 'test_container_liver' )


class Test_liver_instance_level( unittest.TestCase ):
    @classmethod
    def setUpClass( cls ):
        cls.ping_localhost = Ping.count( 1 ).run( 'localhost' )

    def setUp( self ):
        self.liver = Liver( host="instance_localhost", user="instance_user", )

    def test_user_should_be_instance_user( self ):
        self.assertEqual( self.liver.user, "instance_user" )

    def test_host_should_be_instance_host( self ):
        self.assertEqual( self.liver.host, "instance_localhost" )

    @patch( 'chibi_command.common.Ping.run' )
    def test_attach_should_run_ssh( self, ping_run ):
        self.liver.status()
        ping_run.assert_called_once_with( self.liver.host )

    @patch( 'chibi_command.common.Ping.run' )
    def test_property_ping_should_return_ping_result( self, ping_run ):
        ping_run.result_value = self.ping_localhost
        self.liver.ping()
        ping_run.assert_called_once_with( self.liver.host )

    def test_ssh_should_have_instance_user( self ):
        ssh = self.liver.ssh
        self.assertEqual( ssh.user, "instance_user" )

    def test_ssh_should_have_instance_host( self ):
        ssh = self.liver.ssh
        self.assertEqual( ssh.host, "instance_localhost" )


class Test_liver_instance_level_identity_file( unittest.TestCase ):
    def setUp( self ):
        self.temp_folder = Chibi_temp_path()
        self.identity_folder = self.temp_folder.temp_file()
        self.liver = Liver(
            host="instance_localhost", user="instance_user",
            identity_file=self.identity_folder )

    def test_ssh_should_have_instance_host( self ):
        ssh = self.liver.ssh
        self.assertEqual( ssh.identity_file, self.identity_folder )


class Test_liver_class_level_ssh_port( unittest.TestCase ):
    def setUp( self ):
        super().setUp()

        class Test_liver_port( Liver ):
            name = 'test_container_liver'
            user = 'cls_user'
            host = 'localhost'
            ssh_port = 2222

        self.container = Test_liver_port

    def test_when_port_should_be_addded_when_use_ssh( self ):
        ssh = self.container.ssh
        preview = ssh.preview()
        self.assertIn( '-p 2222', preview )


class Test_liver_class_level_identity_file( unittest.TestCase ):
    def setUp( self ):
        super().setUp()

        self.temp_folder = Chibi_temp_path()
        self.identity_folder = self.temp_folder.temp_file()

        class Test_liver_identity( Liver ):
            name = 'test_container_liver'
            user = 'cls_user'
            host = 'localhost'
            identity_file = self.identity_folder

        self.liver = Test_liver_identity

    def test_ssh_should_have_instance_host( self ):
        ssh = self.liver.ssh
        self.assertEqual( ssh.identity_file, self.identity_folder )
