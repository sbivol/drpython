# -*- coding: utf-8 -*-
# DrPython – highly customizable cross-platform IDE for Python.
# Copyright © 2010 Marc 'BlackJack' Rintsch
# SPDX-License-Identifier: GPL-2.0-or-later

#DrFileHistory

from __future__ import with_statement
import wx


class DrFileHistory(wx.FileHistory):
    """Subclass of `wx.FileHistory` acting more like a Python sequence.

    It has a length, index access and is iterable.  Additionally there are
    methods to load and save the list of paths.

    :bug: `LoadFromFile()` and `SaveToFile()` can't cope with filenames ending
        in whitespace or containing newline characters.
    """
    def __init__(self, maxFiles, idBase):
        wx.FileHistory.__init__(self, maxFiles, idBase)
        self.IdBase = idBase
        for i in xrange(self.MaxFiles):
            wx.RegisterId(self.IdBase + i)

    __len__ = wx.FileHistory.GetCount

    def __getitem__(self, index):
        if not (0 <= index < len(self)):
            raise IndexError
        return self.GetHistoryFile(index)

    def __delitem__(self, index):
        if not (0 <= index < len(self)):
            raise IndexError
        self.RemoveFileFromHistory(index)

    def Clear(self):
        """Clears all paths in the history."""
        for dummy in xrange(len(self)):
            del self[0]

    def LoadFromFile(self, filename):
        """Loads the history of paths.

        The current items are replaced by the file content.
        """
        self.Clear()
        with open(filename, 'r') as lines:
            for line in lines:
                self.AddFileToHistory(line.rstrip())

    def SaveToFile(self, filename):
        """Saves the history of paths."""
        with open(filename, 'w') as out_file:
            out_file.writelines(s + '\n' for s in reversed(self))

