# -*- coding: utf-8 -*-
# DrPython – highly customizable cross-platform IDE for Python.
# Copyright © 2005-2010 Franz Steinhäusler <francescoa@users.sourceforge.net>
# SPDX-License-Identifier: GPL-2.0-or-later

# Version 0.0.0 07.01.2005 ... initial version
#Plugin
#ScrollFunctions

#Version: 0.0.1, 08.04.2007.

import wx

def Plugin(DrFrame):

    def OnScrollToBegin (event):
        curline = DrFrame.txtDocument.GetCurrentLine()
        DrFrame.txtDocument.ScrollToLine(curline)
        return True
        #print "Scroll to begin"

    def OnScrollToMiddle (event):
        curline = DrFrame.txtDocument.GetCurrentLine()
        DrFrame.txtDocument.ScrollToLine(curline - DrFrame.txtDocument.LinesOnScreen ()/ 2 )
        return True
        #print "Scroll to middle"

    def OnScrollToEnd (event):
        curline = DrFrame.txtDocument.GetCurrentLine()
        DrFrame.txtDocument.ScrollToLine(curline - DrFrame.txtDocument.LinesOnScreen () + 1)
        return True
        #print "Scroll to end"

    ID_SCROLL_TO_BEGIN = DrFrame.GetNewId()
    ID_SCROLL_TO_MIDDLE = DrFrame.GetNewId()
    ID_SCROLL_TO_END = DrFrame.GetNewId()

    DrFrame.Bind(wx.EVT_MENU, OnScrollToBegin, id = ID_SCROLL_TO_BEGIN)
    DrFrame.Bind(wx.EVT_MENU, OnScrollToMiddle, id = ID_SCROLL_TO_MIDDLE)
    DrFrame.Bind(wx.EVT_MENU, OnScrollToEnd, id = ID_SCROLL_TO_END)

    DrFrame.AddPluginFunction("ScrollFunctions", "Scroll To Begin", OnScrollToBegin)
    DrFrame.AddPluginFunction("ScrollFunctions", "Scroll To Middle", OnScrollToMiddle)
    DrFrame.AddPluginFunction("ScrollFunctions", "Scroll To End", OnScrollToEnd)

    DrFrame.LoadPluginShortcuts("ScrollFunctions")
    scrollmenu = wx.Menu()
    scrollmenu.Append(ID_SCROLL_TO_BEGIN, DrFrame.GetPluginMenuLabel("ScrollFunctions", "Scroll To Begin", "Scroll To Begin"))
    scrollmenu.Append(ID_SCROLL_TO_MIDDLE, DrFrame.GetPluginMenuLabel("ScrollFunctions", "Scroll To Middle", "Scroll To Middle"))
    scrollmenu.Append(ID_SCROLL_TO_END, DrFrame.GetPluginMenuLabel("ScrollFunctions", "Scroll To End", "Scroll To End"))

    DrFrame.viewmenu.AppendSeparator()
    DrFrame.viewmenu.AppendMenu(DrFrame.GetNewId(), "Scroll to", scrollmenu)

