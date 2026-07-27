#!/usr/bin/env python
# -*- coding: utf-8 -*-
import unittest
from unittest.mock import Mock, patch
from chibi_container import Container
from chibi.file import Chibi_path
from chibi.file.temp import Chibi_temp_path
from chibi_container.helper import Scripts_container
from chibi_container.snippets import build_share_folder, prepare_scripts
from chibi_command.script import Bash, Python


class Test_build_share_folder( unittest.TestCase ):
    def setUp( self ):
        super().setUp()
        self.folder = Chibi_temp_path()

    @patch( "chibi.config.configuration" )
    @patch( "chibi.file.Chibi_path.exists" )
    def test_mkdir_if_folder_not_existss( self, exists, config ):
        config.chibi_container.home = self.folder
        build_share_folder()
        self.assertTrue( exists.assert_called_once() )

    @patch( "chibi.config.configuration" )
    def test_mkdir_if_folder_not_existss( self, config ):
        config.chibi_container.home = self.folder
        self.assertTrue( self.folder.is_empty )
        result = build_share_folder()
        self.assertTrue( result.exists )

    @patch( "chibi.file.Chibi_path.mkdir" )
    def test_if_not_send_home_should_be_use_default( self, mkdir ):
        result = build_share_folder()
        result.startswith( Chibi_path( '~' ) )


class Test_prepare_scripts( unittest.TestCase ):
    def setUp( self ):
        super().setUp()

    def test_with_python_shoold_return_python_command( self ):
        result = prepare_scripts( "some_python.py" )
        self.assertIsInstance( result, Python )

    def test_with_bash_shoold_return_bash_command( self ):
        result = prepare_scripts( "some_bash.sh" )
        self.assertIsInstance( result, Bash )
