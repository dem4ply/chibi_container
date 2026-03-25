#!/usr/bin/env python
# -*- coding: utf-8 -*-
import unittest
from chibi_container import Container


class Test_container( Container ):
    name = 'test_container'


class Test_Chibi_container( unittest.TestCase ):
    def setUp( self ):
        pass

    def test_the_name_should_be_the_expected( self ):
        self.assertEqual( Test_container.name, 'test_container' )
