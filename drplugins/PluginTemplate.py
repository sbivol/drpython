#   Programmer:  <name>
#   E-mail:      <email>
#   Note:        Initial Release <date>
#
#   Copyright <year> <name>
#
#   Distributed under the terms of the GPL (GNU Public License)
#
#    DrPython is free software; you can redistribute it and/or modify
#    it under the terms of the GNU General Public License as published by
#    the Free Software Foundation; either version 2 of the License, or
#    (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU General Public License for more details.
#
#    You should have received a copy of the GNU General Public License
#    along with this program; if not, write to the Free Software
#    Foundation, Inc., 59 Temple Place, Suite 330, Boston, MA  02111-1307  USA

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

    d = wx.Dialog(DrFrame, -1, "PluginTemplate Preferences", wx.DefaultPosition, (192, 120), wx.DEFAULT_DIALOG_STYLE | wx.THICK_FRAME)

    if d.ShowModal() == wx.ID_OK:
        f = file(DrFrame.pluginspreferencesdirectory + "/PluginTemplate.preferences.dat", 'w')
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

    DrFrame.PluginTemplate_PluginTemplateDir = DrFrame.pluginsdatdirectory + "/PluginTemplate"
    DrFrame.PluginTemplate_PluginTemplateFile = DrFrame.PluginTemplate_PluginTemplateDir + "/PluginTemplate.txt"
    DrFrame.PluginTemplate_PluginTemplate = []
    DrFrame.PluginTemplate_xxx = True
    prefsfile = DrFrame.pluginspreferencesdirectory + "/PluginTemplate.preferences.dat"
    if os.path.exists(prefsfile):
        f = file(prefsfile, 'r')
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

    DrFrame.AddPluginShortcut_PopUpMenu_Function("PluginTemplate", "Insert PluginTemplate", OnInsertPluginTemplate)
    DrFrame.AddPluginShortcut_PopUpMenu_Function("PluginTemplate", "Show PluginTemplate", OnShowPluginTemplate)
    DrFrame.AddPluginShortcut_PopUpMenu_Function("PluginTemplate", "Edit PluginTemplate", OnEditPluginTemplate)

    DrFrame.LoadPluginShortcuts('PluginTemplate')

    PluginTemplatemenu = wx.Menu()
    PluginTemplatemenu.Append(ID_INSERTPLUGINTEMPLATE, DrFrame.GetPluginMenuLabel('PluginTemplate', 'Insert PluginTemplate', 'Insert PluginTemplate'))
    PluginTemplatemenu.Append(ID_SHOWPLUGINTEMPLATE, DrFrame.GetPluginMenuLabel('PluginTemplate', 'Show PluginTemplate', 'Show PluginTemplate'))
    PluginTemplatemenu.Append(ID_EDITPLUGINTEMPLATE, DrFrame.GetPluginMenuLabel('PluginTemplate', 'Edit PluginTemplate', 'Edit PluginTemplate'))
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

