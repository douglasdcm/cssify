#!/usr/bin/env python

import os
import sys

from test_data import SUPPORTED, UNSUPPORTED

from cssify.cssify import XpathException, cssify

parentdir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, parentdir)
import unittest


class CssifyTest(unittest.TestCase):
    def test_supported(self):
        for path, cssified in SUPPORTED:
            self.assertEqual(cssify(path), cssified)

    def test_unsupported(self):
        for path in UNSUPPORTED:
            self.assertRaises(XpathException, cssify, (path))
