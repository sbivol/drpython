# -*- coding: utf-8 -*-
# DrPython – highly customizable cross-platform IDE for Python.
# Copyright © 2003-2010 Daniel Pozmanter
# SPDX-License-Identifier: GPL-2.0-or-later

#   Requirements(Dependencies):  Install Python, and wxPython.
#
#   Tested On Windows, Linux, Mac OS X
#
#   Icons taken from "Klassic New Crisp Icons" by Asif Ali Rizwaan (therizwaan) from the KDE-LOOK site (some edited a bit).
#   A humble and excellent artist.
#   Oh, the python icon is taken from wxPython.
#   The basic design of the program is meant to roughly (ROUGHLY) mimick DrScheme.
#   The purpose is the same, to provide a simple IDE(integrated development environment) ideal for teaching.
#   The DrPython icon itself was based on the DrScheme icon, with a slightly edited wxpython icon inserted(note yellow tongue, googly eyes).
#
#   This program could not have been written without the wonderful work of the people behind
#   python and wxPython, in particular the Styled Text Control.  Thank you.  Hopefully this tool will be of use.

# lnkDecoderRing

#This loverly little file
#let's people grab file attributes from the
#.lnk file format (windows shortcut).
#
#It does not require any libraries external to python.

# Adapted from the excellent perl code found in smb2web.
# (smb2web by Rolf Howarth)

import string, re

refile = re.compile('(\\\\|[A-Z]\:)(.+)', re.M)
reinvalid = re.compile('(\")|(\t)|(\n)|(\r)', re.M)

def IsFolder(text):
    return ord(text[0x18]) & 0x10

def IsNetwork(text):
    return (ord(text[0x18]) == 0x00) and (ord(text[0x14]) == 1)

def GetPrintableStrings(text):
    strings = []

    cs = ""

    for character in text:
        if character in string.printable:
            cs += character
        else:
            if cs:
                if (refile.search(cs) is not None) and (reinvalid.search(cs) is None):
                    if cs[0] != '/':
                        strings.append(cs)
            cs = ""

    return strings

def ReadLink(filename):
    f = open(filename, 'rb')
    text = f.read()
    f.close()

    return GetPrintableStrings(text)[0].replace('\\', '/')