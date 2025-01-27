# -*- coding: utf-8 -*-
# DrPython – highly customizable cross-platform IDE for Python.
# Copyright © 2010 Franz Steinhäusler <francescoa@users.sourceforge.net>
# SPDX-License-Identifier: GPL-2.0-or-later

#Plugin
#PluginTemplate

#Version: 0.0.0

#this is needed for PyChecker
#import sys
#sys.path.append(<path>)

import wx
import os
#import drPrefsFile
#import re
import drScrolledMessageDialog

def OnAbout(DrFrame):
    PluginTemplate_Version = "0.0.0"
    NameAndVersion = "PluginTemplate:\n\nVersion: " + PluginTemplate_Version + "\n"
    AboutString = NameAndVersion + "By <name>\n\nReleased under the GPL."
    DrFrame.ShowMessage(AboutString, "About")

def OnHelp(DrFrame):
    helpstring = \
"\
"
    drScrolledMessageDialog.ShowMessage (DrFrame, helpstring, "Help PluginTemplate", size = (400, 340))

def OnPreferences(DrFrame):

    d = wx.Dialog(DrFrame, -1, "PluginTemplate Preferences", wx.DefaultPosition, (192, 120), wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER)

    if d.ShowModal() == wx.ID_OK:
        f = open(os.path.join(DrFrame.pluginspreferencesdirectory, "PluginTemplate.preferences.dat"), 'w')
        DrFrame.PluginTemplate_xxx = chkxxx.GetValue()
        f.write("<PluginTemplate.xxx>" + str(GetIntFromBool (DrFrame.PluginTemplate_xxx)) + "</PluginTemplate.xxx>\n")
        f.close()
    d.Destroy()
    wx.MessageBox("please adjust your preferences", "PluginTemplate")

def Plugin(DrFrame):

    def OnInsertPluginTemplate (event):
        pass

    def OnShowPluginTemplate (event, suggest = None, reduce = 0):
        pass

    def OnEditPluginTemplate (event):
        pass

    DrFrame.PluginTemplate_PluginTemplateDir = os.path.join(DrFrame.pluginsdatdirectory, "PluginTemplate")
    DrFrame.PluginTemplate_PluginTemplateFile = os.path.join(DrFrame.PluginTemplate_PluginTemplateDir, "PluginTemplate.txt")
    DrFrame.PluginTemplate_PluginTemplate = []
    DrFrame.PluginTemplate_xxx = True
    prefsfile = os.path.join(DrFrame.pluginspreferencesdirectory, "PluginTemplate.preferences.dat")
    if os.path.exists(prefsfile):
        f = open(prefsfile, 'r')
        text = f.read()
        f.close()
        DrFrame.PluginTemplate_xxx = drPrefsFile.GetPrefFromText(DrFrame.PluginTemplate_xxx, text, "PluginTemplate.scitecompatible", True)

    #create path?
    if not os.path.exists(DrFrame.PluginTemplate_PluginTemplateDir):
        os.mkdir(DrFrame.PluginTemplate_PluginTemplateDir)


    ID_INSERTPLUGINTEMPLATE = DrFrame.GetNewId()
    ID_SHOWPLUGINTEMPLATE = DrFrame.GetNewId()
    ID_EDITPLUGINTEMPLATE = DrFrame.GetNewId()

    DrFrame.Bind(wx.EVT_MENU, OnInsertPluginTemplate, id = ID_INSERTPLUGINTEMPLATE)
    DrFrame.Bind(wx.EVT_MENU, OnShowPluginTemplate, id = ID_SHOWPLUGINTEMPLATE)
    DrFrame.Bind(wx.EVT_MENU, OnEditPluginTemplate, id = ID_EDITPLUGINTEMPLATE)

    DrFrame.AddPluginFunction("PluginTemplate", "Insert PluginTemplate", OnInsertPluginTemplate)
    DrFrame.AddPluginFunction("PluginTemplate", "Show PluginTemplate", OnShowPluginTemplate)
    DrFrame.AddPluginFunction("PluginTemplate", "Edit PluginTemplate", OnEditPluginTemplate)

    DrFrame.LoadPluginShortcuts("PluginTemplate")

    PluginTemplatemenu = wx.Menu()
    PluginTemplatemenu.Append(ID_INSERTPLUGINTEMPLATE, DrFrame.GetPluginMenuLabel("PluginTemplate", "Insert PluginTemplate", "Insert PluginTemplate"))
    PluginTemplatemenu.Append(ID_SHOWPLUGINTEMPLATE, DrFrame.GetPluginMenuLabel("PluginTemplate", "Show PluginTemplate", "Show PluginTemplate"))
    PluginTemplatemenu.Append(ID_EDITPLUGINTEMPLATE, DrFrame.GetPluginMenuLabel("PluginTemplate", "Edit PluginTemplate", "Edit PluginTemplate"))
    DrFrame.editmenu.AppendSeparator()
    DrFrame.editmenu.AppendMenu(DrFrame.GetNewId(), "PluginTemplate", PluginTemplatemenu)


#first
#replace PluginTemplate by your plugin name
#replace <name> by your name
#replace <date> by your date
#replace <email> by your email
#replace <year> by your year
#adjust menus
#fill in about, help
#change and write your plugin
#make your preferences

