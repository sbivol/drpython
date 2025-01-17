# -*- coding: utf-8 -*-
# Copyright © 2007 Daniel Pozmanter
# SPDX-License-Identifier: GPL-2.0-or-later

#drscript
#This currently only works on linux (if you have xterm installed).
#You will need to modify it otherwise.

import wx

arguments = getattr(DrScript, 'RunInTerminalArgs', '')
dialog = wx.TextEntryDialog(DrFrame,
                            'Arguments:',
                            'Set Arguments For Run In Terminal',
                            arguments)
if dialog.ShowModal() == wx.ID_OK:
    DrScript.RunInTerminalArgs = dialog.GetValue()
