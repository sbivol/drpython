# -*- coding: utf-8 -*-
# DrPython – highly customizable cross-platform IDE for Python.
# Copyright © 2003-2004 Daniel Pozmanter
# SPDX-License-Identifier: GPL-2.0-or-later

#Plugin
#Full Screen Support

#Version 0.0.1 08.04.2007

import wx

def OnAbout(DrFrame):
    AboutString = """FullScreen:

Version: 0.0.1

By Daniel Pozmanter

Released under the GPL."""
    DrFrame.ShowMessage(AboutString, "About")

def Plugin(DrFrame):

    def OnToggleFullScreen(event):
        DrFrame.ShowFullScreen(not DrFrame.IsFullScreen(), \
wx.FULLSCREEN_NOTOOLBAR | wx.FULLSCREEN_NOBORDER | wx.FULLSCREEN_NOCAPTION)

    ID_TOGGLE_FULLSCREEN = DrFrame.GetNewId()

    DrFrame.LoadPluginShortcuts("FullScreen")
    DrFrame.viewmenu.AppendSeparator()
    DrFrame.viewmenu.Append(ID_TOGGLE_FULLSCREEN, "Toggle FullScreen Mode")

    DrFrame.Bind(wx.EVT_MENU, OnToggleFullScreen, id=ID_TOGGLE_FULLSCREEN)

    DrFrame.AddPluginFunction("FullScreen", "Toggle FullScreen Mode", OnToggleFullScreen)
