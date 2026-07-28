#!/usr/bin/env python
# -*- coding: utf-8 -*-
import unittest
from unittest.mock import patch
from chibi.file.temp import Chibi_temp_path
from chibi_container.liver import Liver
# from chibi_command.common import Ping
from chibi.file import Chibi_path
from chibi_container.helper import Scripts_container, Provision_container


class Test_liver( Liver ):
    name = 'test_container_liver'
    user = 'cls_user'
    host = 'localhost'

    scripts = Scripts_container()
    scripts.some_scripts = "some_scripts.sh"


class Test_liver_provision( Test_liver ):
    scripts = Scripts_container()
    scripts.some_scripts2 = "some_scripts2.sh"



class Test_liver_class_level( unittest.TestCase ):
    @classmethod
    def setUpClass( cls ):
        cls.temp_folder = Chibi_temp_path()
        cls.provision_file = cls.temp_folder.temp_file( extension="sh" )

        class Test_container_provision_real( Liver ):
            user = 'some_user'
            host = "no_localhost"
            scripts = {
                "provision.sh": cls.provision_file
            }

        cls.cls_container = Test_container_provision_real

    def test_provision_scripts_should_be_expected( self ):
        self.assertEqual(
            Test_liver.scripts,
            { 'some_scripts': 'some_scripts.sh' }
        )
        self.assertEqual(
            Test_liver_provision.scripts,
            {
                'some_scripts': 'some_scripts.sh',
                'some_scripts2': 'some_scripts2.sh'
            }
        )

    def test_provision_target_is_default_expected( self ):
        expected = "/tmp/provision_chibi_container"
        self.assertEqual( Test_liver.provision_target, expected )

    @patch( 'chibi_container.liver.Liver.sync' )
    def test_provision_should_work( self, sync ):
        self.cls_container.provision()
        full_target = Chibi_path( self.cls_container.provision_target )
        full_target = full_target + str( self.provision_file )[1:]
        full_target = (
            'some_user@no_localhost:'
            '/tmp/provision_chibi_container/provision.sh'
        )
        sync.assert_called_with( self.provision_file, full_target )


class Test_liver_instance_level( unittest.TestCase ):
    def setUp( self ):
        self.liver = Test_liver(
            host="instance_localhost", user="instance_user", )

    # @patch( 'chibi_command.common.Ping.run' )
    @unittest.skip( "no implementado" )
    def test_provision_should_work( self ):
        self.liver.provision()
        # ping_run.assert_called_once_with( self.liver.host )


class Test_liver_class_level_with_provison_folders( unittest.TestCase ):
    @classmethod
    def setUpClass( cls ):
        cls.temp_folder = Chibi_temp_path()
        cls.provision_file = cls.temp_folder.temp_file( extension="sh" )
        cls.provision_folder_test = cls.temp_folder.temp_dir()

        class Test_container_provision_real( Liver ):
            user = 'some_user'
            host = "no_localhost"

            scripts = Scripts_container()
            scripts[ 'provision.sh' ] = cls.provision_file

            provision_folders = Provision_container()
            provision_folders.other_scripts = cls.provision_folder_test

        cls.cls_container = Test_container_provision_real

    @patch( 'chibi_container.liver.Liver.sync' )
    def test_should_work( self, sync ):
        self.cls_container.provision()
        sync.assert_called_with(
            self.cls_container.provision_folders.other_scripts,
            'some_user@no_localhost:/tmp/provision_chibi_container/'
        )
