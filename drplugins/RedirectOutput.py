# -*- coding: utf-8 -*-
# DrPython – highly customizable cross-platform IDE for Python.
# Copyright © 2003-2007 Daniel Pozmanter
# SPDX-License-Identifier: GPL-2.0-or-later

#Plugin

#RedirectOutput

#Version: 0.0.2, 08.04.2007.

import wx

def OnAbout(DrFrame):
    AboutString = """RedirectOutput:

Version: 0.0.2

By Daniel Pozmanter

Released under the GPL."""

    DrFrame.ShowMessage(AboutString, "About")

def Plugin(DrFrame):
    def OnToggleRedirectOutput(event):
        #Nifty code from wxPython demo.
        app = wx.GetApp()
        if event.Checked():
            app.RedirectStdio()
        else:
            app.RestoreStdio()

    ID_TOGGLE_REDIRECTOutput = DrFrame.GetNewId()

    DrFrame.LoadPluginShortcuts("RedirectOutput")
    DrFrame.optionsmenu.AppendSeparator()
    DrFrame.optionsmenu.AppendCheckItem(ID_TOGGLE_REDIRECTOutput, "Redirect Output")

    DrFrame.Bind(wx.EVT_MENU, OnToggleRedirectOutput, id=ID_TOGGLE_REDIRECTOutput)

    DrFrame.AddPluginFunction("RedirectOutput", "Redirect Output", OnToggleRedirectOutput)