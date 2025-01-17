# -*- coding: utf-8 -*-
# DrPython – highly customizable cross-platform IDE for Python.
# Copyright © 2003-2004 Daniel Pozmanter
# SPDX-License-Identifier: GPL-2.0-or-later

#Plugin
#Shell Menu

#Version: 1.0.1, 08.04.2007.

import wx
import wx.lib.dialogs

def OnAbout(DrFrame):
    Version = "Shell Menu: Version: 1.0.1\n"
    AboutString = Version + "By Daniel Pozmanter\n\nReleased under the GPL."
    d = wx.lib.dialogs.ScrolledMessageDialog(DrFrame, AboutString, "About")
    d.ShowModal()
    d.Destroy()

def Plugin(DrFrame):
    def OnRunInPrompt(event):
        d = wx.TextEntryDialog(DrFrame, "Enter Shell Command:", "Run Shell Command In Prompt", DrFrame.InPromptCommand)
        answer = d.ShowModal()
        v = d.GetValue()
        d.Destroy()
        if answer == wx.ID_OK:
            DrFrame.Execute(v)

    def OnRunWithShell(event):
        d = wx.TextEntryDialog(DrFrame, "Enter Shell Command:", "Run Shell Command In wx.Shell", DrFrame.ShellCommand)
        answer = d.ShowModal()
        v = d.GetValue()
        d.Destroy()
        if answer == wx.ID_OK:
            DrFrame.ShellCommand = v
            wx.Shell(v)

    ID_IN_PROMPT = DrFrame.GetNewId()
    ID_WX_SHELL = DrFrame.GetNewId()

    DrFrame.InPromptCommand = ""
    DrFrame.ShellCommand = ""

    DrFrame.LoadPluginShortcuts("ShellMenu")

    shellmenu = wx.Menu()
    shellmenu.Append(ID_IN_PROMPT, "Run In Prompt")
    shellmenu.Append(ID_WX_SHELL, "wx.Shell")

    DrFrame.programmenu.AppendSeparator()
    DrFrame.programmenu.AppendMenu(DrFrame.GetNewId(), "Shell Command", shellmenu)

    DrFrame.Bind(wx.EVT_MENU, OnRunInPrompt, id=ID_IN_PROMPT)
    DrFrame.Bind(wx.EVT_MENU, OnRunWithShell, id=ID_WX_SHELL)

    DrFrame.AddPluginFunction("ShellMenu", "OnRunInPrompt", OnRunInPrompt)
    DrFrame.AddPluginFunction("ShellMenu", "OnRunWithShell", OnRunWithShell)
