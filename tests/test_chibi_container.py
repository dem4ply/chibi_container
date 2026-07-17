#!/usr/bin/env python
# -*- coding: utf-8 -*-
import unittest
from chibi_container import Container
from chibi.file.temp import Chibi_temp_path
from chibi_container.helper import Scripts_container


class Test_container( Container ):
    name = 'test_container'


class Test_Chibi_container( unittest.TestCase ):
    def setUp( self ):
        pass

    def test_the_name_should_be_the_expected( self ):
        self.assertEqual( Test_container.name, 'test_container' )

    def test_status_files_should_have_scripts( self ):
        temp = Chibi_temp_path()
        file = temp.temp_file( extension="sh" )

        class Test_container_inner( Container ):
            scripts = Scripts_container()
            scripts.no_exists = "no_exists.sh"
            scripts.exists = file

        self.assertIn( 'scripts', Test_container_inner.status_files )
        self.assertEqual(
            Test_container_inner.status_files,
            {
                "scripts": {
                    "no_exists": False,
                    "exists": True,
                }
            }
        )

    def test_missing_files_should_have_scripts( self ):
        temp = Chibi_temp_path()
        file = temp.temp_file( extension="sh" )

        class Test_container_inner_missing( Container ):
            scripts = Scripts_container()
            scripts.no_exists = "no_exists.sh"
            scripts.exists = file

        self.assertEqual(
            Test_container_inner_missing.missing_files,
            {
                "scripts": {
                    "no_exists": True,
                }
            }
        )
