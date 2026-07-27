#!/usr/bin/env python
# -*- coding: utf-8 -*-
import unittest
from unittest.mock import patch

from chibi.file.temp import Chibi_temp_path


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
