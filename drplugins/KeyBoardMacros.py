# -*- coding: iso-8859-1 -*-
#   Programmer: Franz Steinhaeusler
#   E-mail:     francescoa@users.sourceforge.net
#   Note:       You must reply to the verification e-mail to get through.
#
#   Copyright 2004-2005 Franz Steinhaeusler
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
#KeyBoard Macros
# 0.0.0 26.09.2004
# 0.0.1 28.09.2004
# 0.0.2 02.10.2004
# 0.0.3 11.10.2004
#bugfix (forgot to Replace DrText with DrMacroText)
# 0.0.4 20.10.2004 (line endings unix)
# 0.0.5 26.10.2004 Adapted Changes from Open File
#take care: should be loaded rather at the beginning: at least befor sessions
# 0.0.6 20.12.2004 Adapted Changes from Open File as of drpython 3.7.8
# 0.0.7 07.01.2004 Adapted Changes from Open File as of drpython 3.8.3
# 0.0.8 21.01.2004 Adapted Changes from Open File as of drpython 3.9.1
# 0.0.9 24.01.2004 Adapted Changes from Open File as of drpython 3.9.3
# 0.1.0 15.02.2005 Adapted Changes from DrPython of drpython 3.10.4 (no need to overwrite onopen anymore)
# 0.1.1 08.04.2007

# 0.2.0 10.08.2010 complete rewrite:
#tossed away initializing and DrMacroText; added new useful and practical funcitons;
#redesign of recording (only needed events)
#redesign of macro files (.dma)

#for changes please see changelog.txt


#this is needed for PyChecker
import sys
#sys.path.append('c:/Eigene Dateien/python/drpython')


import wx
from drText import DrText
import drShortcuts
import os
from drpython import drPanel
from drPrompt import DrPrompt
from drFindReplaceDialog import drFindReplaceDialog, drFinder
import drFileDialog
import drPrefsFile
import drEncoding


def OnAbout(DrFrame):
    NameAndVersion = "KeyBoard Macros:\n\nVersion: 0.2.0\n"
    AboutString = NameAndVersion + "Franz Steinhaeusler\n\nReleased under the GPL.\n"
    DrFrame.ShowMessage(AboutString, "About")


def OnHelp(DrFrame):
    DrFrame.ShowMessage("KeyBoard Macros.\nNo Help available yet.", "Help")

def OnPreferences(DrFrame):

    def GetIntFromBool (b):
        if b:
            return 1
        else:
            return 0

    d = wx.Dialog(DrFrame, -1, ("KeyBoard Macro Preferences"), wx.DefaultPosition, (192, 120), wx.DEFAULT_DIALOG_STYLE | wx.THICK_FRAME)
    chkExtendedFunctions = wx.CheckBox(d, -1, "Extended Functions", wx.Point(20, 20))
    wx.Button(d, wx.ID_CANCEL, "Cancel", wx.Point(10, 50))
    wx.Button(d, wx.ID_OK, "Ok", wx.Point(90, 50))
    chkExtendedFunctions.SetValue(DrFrame.KeyBoardMacros_ExtendedFunctions)

    if d.ShowModal() == wx.ID_OK:
        f = open(os.path.join(DrFrame.pluginspreferencesdirectory, "keyboardmacros.preferences.dat"), 'w')
        DrFrame.KeyBoardMacros_ExtendedFunctions = chkExtendedFunctions.GetValue()
        f.write("<keyboardmacros.extendedfunctions>" + str(GetIntFromBool (DrFrame.KeyBoardMacros_ExtendedFunctions)) + "</keyboardmacros.extendedfunctions>\n")
        f.close()
    d.Destroy()


class LoadMacroSelectiondlg(wx.Dialog):
    def __init__ (self, parent, choices):
        wx.Dialog.__init__ (self, parent, -1, "Choose Macro", wx.DefaultPosition,  (600, 300), wx.DEFAULT_DIALOG_STYLE | wx.MAXIMIZE_BOX | wx.THICK_FRAME | wx.RESIZE_BORDER)
        self.btnOk = wx.Button(self, wx.ID_OK, "&Ok", pos = (490, 50))
        self.btnCancel = wx.Button(self, wx.ID_CANCEL, "&Cancel", pos = (490, 100))
        self.list = wx.ListBox(self, 403, pos = (20, 35), size = (450, 200), choices = choices)

        self.Bind(wx.EVT_BUTTON,  self.OnbtnOk, id = wx.ID_OK)
        self.Bind(wx.EVT_BUTTON,  self.OnbtnCancel, id = wx.ID_CANCEL)
        self.Bind(wx.EVT_LISTBOX_DCLICK, self.OnbtnOk)
        if self.list.GetCount() > 0:
            self.list.SetSelection (0)
        self.list.SetFocus ()
        self.btnOk.SetDefault()

    def OnbtnOk (self, event):
        self.EndModal(1)

    def OnbtnCancel (self, event):
        self.EndModal(0)

#this function should be in Plugin, its only because of wanting to use lambda functions
def OnMacroDisplayName(DrFrame, event):
    #DrFrame=wx.GetApp().GetTopWindow()
    if DrFrame.KeyBoardMacros_CurrentMacroName == '':
        DrFrame.ShowMessage("No Macro", "Current Macro")
    else:
        DrFrame.ShowMessage(DrFrame.KeyBoardMacros_CurrentMacroName, "Current Macro")

def Plugin(DrFrame):

    def EventAppend (event):

        # m_shiftDown m_controlDown m_altDown m_keyCode SetEventType
        DrFrame.KeyBoardMacros_macro_events_collected.append([])
        DrFrame.KeyBoardMacros_macro_events_collected[-1].append (event.m_shiftDown)
        DrFrame.KeyBoardMacros_macro_events_collected[-1].append (event.m_controlDown)
        DrFrame.KeyBoardMacros_macro_events_collected[-1].append (event.m_altDown)
        DrFrame.KeyBoardMacros_macro_events_collected[-1].append (event.m_keyCode)
        DrFrame.KeyBoardMacros_macro_events_collected[-1].append (event.GetEventType())

        #print "event append", event.m_shiftDown, event.m_controlDown, event.m_altDown, event.m_keyCode, event.GetEventType()

        if event.GetEventType() == wx.wxEVT_CHAR:
            #keep only events, which are really needed, to get more overview and the macro files are shorter; measured out
            #hopefully this fiddling around makes no bugs
            if  event.m_shiftDown or event.m_controlDown or event.m_altDown:
                DrFrame.KeyBoardMacros_macro_events_collected.pop(-1) #last
                DrFrame.KeyBoardMacros_macro_events_collected.pop(-2) # and then the last before last (third last at the beginning)
            else:
                DrFrame.KeyBoardMacros_macro_events_collected.pop(-2) #last before last
                if (len(DrFrame.KeyBoardMacros_macro_events_collected)) >= 2:
                    if DrFrame.KeyBoardMacros_macro_events_collected[-2][4] == wx.wxEVT_KEY_DOWN and \
                       DrFrame.KeyBoardMacros_macro_events_collected[-2][3] == wx.WXK_SHIFT:
                            DrFrame.KeyBoardMacros_macro_events_collected.pop(-2) #last before last

        if event.GetEventType() == wx.wxEVT_KEY_DOWN:
            if event.m_shiftDown or event.m_controlDown or event.m_altDown:
                if event.m_keyCode > 255:
                    DrFrame.KeyBoardMacros_macro_events_collected.pop(-2) #last before last

    def OnChar():
        #print "event onchar", DrFrame.currentevent
        if DrFrame.KeyBoardMacros_Recording:
            EventAppend(DrFrame.currentevent)
        #print "OnChar keyboard macros"

    def OnKeyDown():
        #print "event onkeydown", DrFrame.currentevent
        if DrFrame.KeyBoardMacros_Recording:
            EventAppend(DrFrame.currentevent)
        #print "OnKeyDown keyboard macros"

    def OnMacroLoad(event):
        #temporary macro save?
        if DrFrame.KeyBoardMacros_macro_recorded:
            answer = wx.MessageBox('Would you like to save current Keystroke macro?', "Macros", wx.YES_NO | wx.ICON_QUESTION)
            if answer == wx.YES:
                OnMacroSave(event)

        if not os.path.exists(DrFrame.KeyBoardMacros_MacroDir):
            os.mkdir(DrFrame.KeyBoardMacros_MacroDir)
        files = os.listdir (DrFrame.KeyBoardMacros_MacroDir)
        macronames = list()
        for i in files:
            if i.endswith(".dma"):
                macronames.append(i)
        #case insensitive
        #split extension
        macronames = [i[:-4] for i in macronames]
        #todo: option or nocase compare?
        macronames.sort (lambda a, b: cmp(a.lower(), b.lower()))

        from drSingleChoiceDialog import drSingleChoiceDialog

        dlg = drSingleChoiceDialog(DrFrame, "Select a macro from the list", macronames, header="Select Macro to Load or Edit", editbutton="  &Edit  ", sort=False)
        dlg.SetSize((300, 100))
        dlg.listChoices.Select(DrFrame.KeyboardMacrosLoadLastPointer)
        dlg.listChoices.Focus(DrFrame.KeyboardMacrosLoadLastPointer)
        answer = dlg.ShowModal()
        dlg.Destroy()

        if answer in [wx.ID_OK, wx.ID_EDIT]:
            macroname = dlg.GetStringSelection()
            DrFrame.KeyboardMacrosLoadLastPointer= dlg.GetSelection()
            DrFrame.KeyBoardMacros_macrofilename = os.path.join(DrFrame.KeyBoardMacros_MacroDir, macroname + '.dma')

            if answer == wx.ID_OK:
                OnMacroLoadFile()

            #wx.ID_EDIT
            else:
                DrFrame.OpenOrSwitchToFile(DrFrame.KeyBoardMacros_macrofilename)

    def OnMacroLoadCurrent(event):
        if not DrFrame.KeyBoardMacros_CurrentMacroName:
            wx.MessageBox("No macro was loaded before", "KeyBoard macros")
            return

        if not DrFrame.KeyBoardMacros_macrofilename:
            wx.MessageBox('No macro was loaded before', "Keyboard Macros")
            return

        if DrFrame.KeyBoardMacros_macro_recorded:
            #for the case, the user has recored in the meantime other keyboard macros
            answer = wx.MessageBox('Would you like to save current Keystroke macro?', "Keyboard Macros", wx.YES_NO | wx.ICON_QUESTION)
            if answer == wx.YES:
                OnMacroSave(event)
        DrFrame.OpenOrSwitchToFile(DrFrame.KeyBoardMacros_macrofilename)

    def OnMacroLoadFile():
        f= open(DrFrame.KeyBoardMacros_macrofilename, "r")
        firstline = True
        for line in f.readlines():
            if firstline:
                firstline = False
                if line.strip() != DrFrame.KeyBoardMacros_FileSignature:
                    wx.MessageBox("'" + DrFrame.KeyBoardMacros_macrofilename + "' does not seem to be a regular macrofile", "Load Macrofile")
                    return
                else:
                    DrFrame.KeyBoardMacros_CurrentMacroName = os.path.splitext(os.path.basename(DrFrame.KeyBoardMacros_macrofilename))[0]
                    DrFrame.KeyBoardMacros_macro_events_collected = [] #clear not before that fact, that it is a regular file; so the events stay

            commentpos = line.find('#')
            if commentpos > -1:
                line = line[:commentpos]
            line = line.strip()
            if not line:
                continue
            DrFrame.KeyBoardMacros_macro_events_collected.append ([])
            elements = line.split()
            if len (elements) < 5:
                wx.MessageBox("wrong line: '%s': less than 5 entries" % line, "KeyBoard macros")
            else:
                #print "appending line", line
                DrFrame.KeyBoardMacros_macro_events_collected[-1].append(elements[0] == "Shift") #   shift down
                DrFrame.KeyBoardMacros_macro_events_collected[-1].append(elements[1] == "Ctrl")  # control down
                DrFrame.KeyBoardMacros_macro_events_collected[-1].append(elements[2] == "Alt")   #     alt down
                if elements[3].isdigit():
                    keycode = int (elements[3])
                else:
                    keycode = ord (elements[3])
                DrFrame.KeyBoardMacros_macro_events_collected[-1].append(keycode)  # keycode
                eventtype = wx.wxEVT_KEY_DOWN
                if elements[4] == "CHAR":
                    eventtype = wx.wxEVT_CHAR
                DrFrame.KeyBoardMacros_macro_events_collected[-1].append(eventtype)      # extenttype
        f.close()
        DrFrame.KeyBoardMacros_macro_recorded = False

    def OnMacroReload(event):
        if DrFrame.KeyBoardMacros_macro_recorded:
            answer = wx.MessageBox('Would you like to save current Keystroke macro?', "Keyboard Macros", wx.YES_NO | wx.ICON_QUESTION)
            if answer == wx.YES:
                OnMacroSave(event)

        #check before
        f = open(DrFrame.txtDocument.filename, "r")
        line = f.readline()
        if line.strip() != DrFrame.KeyBoardMacros_FileSignature:
            answer = wx.MessageBox('No valid macro file', "Keyboard Macros")
            return
        f.close()


        DrFrame.KeyBoardMacros_macro_recorded = False # it is lost anyway then, don't annoy the user asking again and again
        DrFrame.KeyBoardMacros_macrofilename = DrFrame.txtDocument.filename
        OnMacroLoadFile()

    def OnMacroReplay (event):
        if DrFrame.KeyBoardMacros_macro_events_collected == []:
            DrFrame.ShowMessage("No Macro Recorded", "Keyboard Macros")
            return

        DrFrame.SetStatusText("Run Macro: '" + DrFrame.KeyBoardMacros_CurrentMacroName + "'", 3)

        for i in range (len(DrFrame.KeyBoardMacros_macro_events_collected)):

            evt = wx.KeyEvent()
            evt.m_shiftDown = DrFrame.KeyBoardMacros_macro_events_collected[i][0]
            evt.m_controlDown = DrFrame.KeyBoardMacros_macro_events_collected[i][1]
            evt.m_altDown = DrFrame.KeyBoardMacros_macro_events_collected[i][2]
            evt.m_keyCode = DrFrame.KeyBoardMacros_macro_events_collected[i][3]
            evt.SetEventType(DrFrame.KeyBoardMacros_macro_events_collected[i][4])
            DrFrame.txtDocument.GetEventHandler().ProcessEvent(evt)

    def OnMacroSave(event):
        if DrFrame.KeyBoardMacros_macro_events_collected == []:
            DrFrame.ShowMessage("No Macro recorded", "Warning")
            return
        elif not DrFrame.KeyBoardMacros_macro_recorded:
            if wx.MessageBox("No Macro was recorded, save again to the same or to another name?", "Warning", wx.YES_NO | wx.ICON_QUESTION) != wx.YES:
                return
        #else:
        if not os.path.exists(DrFrame.KeyBoardMacros_MacroDir):
            os.mkdir(DrFrame.KeyBoardMacros_MacroDir)
        olddir = DrFrame.ddirectory
        DrFrame.ddirectory  = DrFrame.KeyBoardMacros_MacroDir
        dlg = drFileDialog.FileDialog(DrFrame, "Save File As", "DrPython Macro (*.dma)|*.dma", IsASaveDialog = True)
        DrFrame.ddirectory  = olddir
        if not DrFrame.KeyBoardMacros_macro_recorded: #it was loaded before, suggest old name per default
            dlg.SetFilename(os.path.basename(DrFrame.KeyBoardMacros_macrofilename))
        if dlg.ShowModal() == wx.ID_OK:
            fname = dlg.GetPath().replace('\\', '/')
            if fname.lower()[-4:] != '.dma':
                fname += '.dma'
            DrFrame.KeyBoardMacros_CurrentMacroName = os.path.splitext (os.path.basename(fname)) [0]
            DrFrame.KeyBoardMacros_macrofilename = fname
        else:
            return
        DrFrame.KeyBoardMacros_macro_recorded = False
        f = open (fname, "w")

        f.write (DrFrame.KeyBoardMacros_FileSignature + "\n")
        f.write ("# Description:\n")
        f.write ("# Shift  Ctrl   Alt key    Event\n")
        for entry in DrFrame.KeyBoardMacros_macro_events_collected:
            x = 0
            shortcutdescribe = True
            for i in range(len(entry)):
                j = entry[i]
                if i == len(entry) - 1:
                    j = ["CHAR", "KEY_DOWN"] [j != wx.wxEVT_CHAR]
                if i == 0:
                    stellen = 7
                elif i < 3:
                    stellen = 5
                elif i == 3:
                    stellen = 3
                else:
                    stellen = 8
                if i < 3:
                    if not j:
                        j = "-"
                    else:
                        j = ["Shift", "Ctrl", "Alt"][i]
                elif i == 3:
                    key = entry[-2]
                    if key >= ord(' ') and key <= ord('~'):
                        shortcutdescribe = False
                        j = chr(key)
                    else:
                        j = str(key)
                f.write ("%*s " % (stellen, j))
            stellen = 0
            #print stellen
            key = entry[-2]
            keystr = drShortcuts.wxKeyDictionary.get(key, "")
            if not keystr:
                #if key < 128:
                if key < 256:
                    keystr = chr(key)
                else:
                    keystr = "?"
            keystr = "'" + keystr + "'"
            f.write("#")
            if shortcutdescribe:
                f.write(" %-10s" % keystr)

            f.write ('\n')
        f.close()

    def OnMacroStartStopRecording (event):
        DrFrame.KeyBoardMacros_Recording = not DrFrame.KeyBoardMacros_Recording
        if DrFrame.KeyBoardMacros_Recording:
            DrFrame.KeyBoardMacros_macro_events_collected = []
            DrFrame.KeyBoardMacros_BlinkStatusBarTimer = wx.Timer(DrFrame)
            DrFrame.KeyBoardMacros_BlinkStatusBarTimer.Start(500)
        else:
            DrFrame.KeyBoardMacros_BlinkStatusBarTimer.Stop()
            DrFrame.SetStatusText("", 2)
            if DrFrame.KeyBoardMacros_macro_events_collected:
                DrFrame.KeyBoardMacros_macro_recorded = True
            #print DrFrame.KeyBoardMacros_macro_events_collected[-1][4]
            if DrFrame.KeyBoardMacros_macro_events_collected[-1][3] == wx.WXK_ALT \
                and DrFrame.KeyBoardMacros_macro_events_collected[-1][4] == wx.wxEVT_KEY_DOWN: #last alt key for keyboard macros recording (Alt + Key down) remove
                DrFrame.KeyBoardMacros_macro_events_collected.pop()
            if DrFrame.KeyBoardMacros_macro_events_collected:
                DrFrame.KeyBoardMacros_CurrentMacroName = "<Temporary Macro>"

    def OnStatusBarMacroBlinkTimer (event):
        DrFrame.KeyBoardMacros_toggle_status_bar = not DrFrame.KeyBoardMacros_toggle_status_bar
        if DrFrame.KeyBoardMacros_toggle_status_bar:
            DrFrame.SetStatusText("Recording Macro", 2)
        else:
            DrFrame.SetStatusText("", 2)

    #vars
    DrFrame.Bind (wx.EVT_TIMER, OnStatusBarMacroBlinkTimer)
    DrFrame.KeyBoardMacros_ExtendedFunctions = True
    DrFrame.KeyBoardMacros_toggle_status_bar = False
    DrFrame.KeyBoardMacros_macro_recorded = False
    DrFrame.KeyBoardMacros_macro_events_collected = []
    DrFrame.KeyBoardMacros_MacroDir = os.path.join(DrFrame.pluginsdatdirectory, "macros")
    DrFrame.KeyBoardMacros_Recording = False
    DrFrame.KeyBoardMacros_FileSignature = "# Keyboard Macro File"
    DrFrame.KeyboardMacrosLoadLastPointer = 0

    #maybe a litte confusing, why 2 variables (DrFrame.KeyBoardMacros_CurrentMacroName): here is only the file (it can be loaded as textfile without loaded as macro)
    DrFrame.KeyBoardMacros_CurrentMacroName = ""
    DrFrame.KeyBoardMacros_macrofilename = ""

    if os.path.exists(os.path.join(DrFrame.pluginspreferencesdirectory, "keyboardmacros.preferences.dat")):
        f = open(os.path.join(DrFrame.pluginspreferencesdirectory, "keyboardmacros.preferences.dat"), 'r')
        text = f.read()
        f.close()
        DrFrame.KeyBoardMacros_ExtendedFunctions = drPrefsFile.GetPrefFromText(DrFrame.KeyBoardMacros_ExtendedFunctions, text, "keyboardmacros.extendedfunctions", True)

    ID_MACRO_START_STOP_RECORDING = DrFrame.GetNewId()
    ID_MACRO_REPLAY = DrFrame.GetNewId()

    DrFrame.Bind(wx.EVT_MENU, OnMacroStartStopRecording, id = ID_MACRO_START_STOP_RECORDING)
    DrFrame.Bind(wx.EVT_MENU, OnMacroReplay, id=ID_MACRO_REPLAY)

    DrFrame.AddPluginFunction("KeyBoardMacros", "Start/Stop Macro Recording", OnMacroStartStopRecording)
    DrFrame.AddPluginFunction("KeyBoardMacros", "Macro Replay", OnMacroReplay)


    if DrFrame.KeyBoardMacros_ExtendedFunctions:

        ID_MACRO_LOAD = DrFrame.GetNewId()
        ID_MACRO_SAVE = DrFrame.GetNewId()
        ID_MACRO_DISPLAY_NAME = DrFrame.GetNewId()
        ID_MACRO_RELOAD = DrFrame.GetNewId()
        ID_MACRO_LOAD_CURRENT = DrFrame.GetNewId()


        DrFrame.Bind(wx.EVT_MENU, OnMacroLoad, id=ID_MACRO_LOAD)
        DrFrame.Bind(wx.EVT_MENU, OnMacroSave, id=ID_MACRO_SAVE)
        #DrFrame.Bind(wx.EVT_MENU, OnMacroDisplayName, id=ID_MACRO_DISPLAY_NAME)
        DrFrame.Bind(wx.EVT_MENU,lambda evt:OnMacroDisplayName(DrFrame,evt),id=ID_MACRO_DISPLAY_NAME)
        DrFrame.Bind(wx.EVT_MENU, OnMacroReload, id=ID_MACRO_RELOAD)
        DrFrame.Bind(wx.EVT_MENU, OnMacroLoadCurrent, id=ID_MACRO_LOAD_CURRENT)

        DrFrame.AddPluginFunction("KeyBoardMacros", "Load/Edit Macro", OnMacroLoad)
        DrFrame.AddPluginFunction("KeyBoardMacros", "Save Macro", OnMacroSave)
        DrFrame.AddPluginFunction("KeyBoardMacros", "Display Macro Name", OnMacroDisplayName)
        DrFrame.AddPluginFunction("KeyBoardMacros", "Reload Macro", OnMacroReload)
        DrFrame.AddPluginFunction("KeyBoardMacros", "Open Current Macro as File", OnMacroLoadCurrent)

    DrFrame.LoadPluginShortcuts('KeyBoardMacros')

    kbmacrosmenu = wx.Menu()
    kbmacrosmenu.Append(ID_MACRO_START_STOP_RECORDING, DrFrame.GetPluginMenuLabel('KeyBoardMacros', 'Start/Stop Macro Recording', '&Start/Stop Macro Recording'))
    kbmacrosmenu.Append(ID_MACRO_REPLAY, DrFrame.GetPluginMenuLabel('KeyBoardMacros', 'Macro Replay', '&Macro Replay'))

    if DrFrame.KeyBoardMacros_ExtendedFunctions:
        kbmacrosmenu.Append(ID_MACRO_LOAD, DrFrame.GetPluginMenuLabel('KeyBoardMacros', 'Load/Edit Macro', '&Load/Edit Macro...'))
        kbmacrosmenu.Append(ID_MACRO_SAVE, DrFrame.GetPluginMenuLabel('KeyBoardMacros', 'Save Macro', 'S&ave Macro...'))
        kbmacrosmenu.Append(ID_MACRO_DISPLAY_NAME, DrFrame.GetPluginMenuLabel('KeyBoardMacros', 'Display Macro Name', '&Display Macro Name'))
        kbmacrosmenu.Append(ID_MACRO_RELOAD, DrFrame.GetPluginMenuLabel('KeyBoardMacros', 'Reload Macro', '&Reload Macro'))
        kbmacrosmenu.Append(ID_MACRO_LOAD_CURRENT, DrFrame.GetPluginMenuLabel('KeyBoardMacros', 'Open Current Macro as File', 'O&pen Current Macro as File'))

    DrFrame.editmenu.AppendSeparator()
    DrFrame.editmenu.AppendMenu(DrFrame.GetNewId(), "&Keyboard macros", kbmacrosmenu)

    DrFrame.PBind(DrFrame.EVT_DRPY_DRTEXT_ONKEY_DOWN_START, OnKeyDown)
    DrFrame.PBind(DrFrame.EVT_DRPY_DRTEXT_ONCHAR_START, OnChar)

