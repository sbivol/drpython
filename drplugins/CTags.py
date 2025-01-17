# -*- coding: utf-8 -*-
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
#CTags

#21.08.2004 initial version 0.0.0
#28.08.2004         version 0.0.1
#21.01.2005         version 0.0.2
#08.04.2007         version 0.0.3
#29.03.2012         version 0.0.4
#see Changelog_CTags.txt for details

#for pychecker
#import sys
#sys.path.append('...')


import wx
import drScrolledMessageDialog
import os
import re
import drPrefsFile

MAX_HIST = 10

def OnAbout(DrFrame):
    Version = "0.0.3"
    NameAndVersion = "CTags:\n\nVersion: " + Version + "\n"
    AboutString = NameAndVersion + "By Franz Steinhaeusler\n\nReleased under the GPL."
    drScrolledMessageDialog.ShowMessage(DrFrame, AboutString, "About")

def OnHelp(DrFrame):
    drScrolledMessageDialog.ShowMessage(DrFrame, "CTags\n\nYou can scan manually for example:\n \
/usr/bin/ctags -R -N --sort=yes /usr/local/include <ctags location dir>", "Help")

def OnPreferences(DrFrame):
    d = CTagsPrefsDialog(DrFrame, -1)
    d.ShowModal()
    d.Destroy()

class CTagsPrefsDialog(wx.Dialog):

    def __init__(self, parent, id):

        wx.Dialog.__init__(self, parent, id, "CTags Preferences", wx.Point(50, 50), (600, 130), wx.DEFAULT_DIALOG_STYLE | wx.MAXIMIZE_BOX | wx.THICK_FRAME | wx.RESIZE_BORDER)

        self.parent = parent

        self.theSizer = wx.FlexGridSizer(0, 3, 5, 10)

        self.ID_CLOSE = 101
        self.ID_CTAGSEXE = 102
        self.ID_CTAGS = 103

        self.txtCtagsExeLocation = wx.TextCtrl(self, self.ID_CTAGSEXE, self.parent.CTags_CTagsExeLocation)
        self.txtCtagsLocation = wx.TextCtrl(self, self.ID_CTAGS, self.parent.CTags_CTagsLocation)
        self.txtCtagsFirstDir = wx.TextCtrl(self, self.ID_CTAGS, self.parent.CTags_CTagsFirstDir)
        self.txtCtagsSecondDir = wx.TextCtrl(self, self.ID_CTAGS, self.parent.CTags_CTagsSecondDir)

        self.btnClose = wx.Button(self, self.ID_CLOSE, "   &Close   ")

        self.theSizer = wx.FlexGridSizer(0, 3, 5, 10)
        self.theSizer.AddGrowableCol (1)

        self.theSizer.Add(wx.StaticText(self, -1, "CTagsExe Location:"), 1, wx.SHAPED)
        self.theSizer.Add(self.txtCtagsExeLocation, 1, wx.GROW)
        self.theSizer.Add(self.btnClose, 1, wx.SHAPED)

        self.theSizer.Add(wx.StaticText(self, -1, "CTags Location:"), 1, wx.SHAPED)
        self.theSizer.Add(self.txtCtagsLocation, 1, wx.GROW)
        self.theSizer.Add(wx.StaticText(self, -1, "   "), 1, wx.SHAPED)
        self.theSizer.Add(wx.StaticText(self, -1, "CTags First Dir:"), 1, wx.SHAPED)
        self.theSizer.Add(self.txtCtagsFirstDir, 1, wx.GROW)
        self.theSizer.Add(wx.StaticText(self, -1, "   "), 1, wx.SHAPED)
        self.theSizer.Add(wx.StaticText(self, -1, "CTags Second Dir:"), 1, wx.SHAPED)
        self.theSizer.Add(self.txtCtagsSecondDir, 1, wx.GROW)
        self.theSizer.Add(wx.StaticText(self, -1, "   "), 1, wx.SHAPED)

        self.SetAutoLayout(True)
        self.SetSizer(self.theSizer)

        self.Bind(wx.EVT_BUTTON,  self.OnbtnClose, id = self.ID_CLOSE)

    def OnbtnClose (self, event):

        self.parent.CTags_CTagsExeLocation = self.txtCtagsExeLocation.GetValue()
        self.parent.CTags_CTagsLocation    = self.txtCtagsLocation.GetValue()
        self.parent.CTags_CTagsFirstDir    = self.txtCtagsFirstDir.GetValue()
        self.parent.CTags_CTagsFSecondDir  = self.txtCtagsSecondDir.GetValue()

        preffile = os.path.join(self.parent.pluginspreferencesdirectory, "CTags.preferences.dat")
        f = open(preffile, 'w')

        f.write("<ctags.CTagsExeLocation>" + self.parent.CTags_CTagsExeLocation + "</ctags.CTagsExeLocation>\n")
        f.write("<ctags.CTagsLocation>"    + self.parent.CTags_CTagsLocation    + "</ctags.CTagsLocation>\n")
        f.write("<ctags.CTagsFirstDir>"    + self.parent.CTags_CTagsFirstDir    + "</ctags.CTagsFirstDir>\n")
        f.write("<ctags.CTagsSecondDir>"   + self.parent.CTags_CTagsSecondDir   + "</ctags.CTagsSecondDir>\n")

        f.close()
        if self.GetParent().prefs.enablefeedback:
            drScrolledMessageDialog.ShowMessage(self, ("Succesfully wrote to:\n"  + preffile + "\nand updated the current instance of DrPython."), "Saved Preferences")

        self.EndModal (0)



def Plugin(DrFrame):

    class MulitpleSelectiondlg(wx.Dialog):
        def __init__ (self, parent, choices):
            wx.Dialog.__init__ (self, parent, -1, "Multiple CTags", wx.DefaultPosition,  (600, 300), wx.DEFAULT_DIALOG_STYLE | wx.MAXIMIZE_BOX | wx.THICK_FRAME | wx.RESIZE_BORDER)
            self.btnOk = wx.Button(self, wx.ID_OK, "&Ok", pos = (490, 50))
            self.btnCancel = wx.Button(self, wx.ID_CANCEL, "&Cancel", pos = (490, 100))
            self.list = wx.ListBox(self, 403, pos = (20, 35), size = (450, 200), choices = choices)

            self.Bind(wx.EVT_BUTTON,  self.OnbtnOk, id = wx.ID_OK)
            self.Bind(wx.EVT_BUTTON,  self.OnbtnCancel, id = wx.ID_CANCEL)
            self.Bind(wx.EVT_LISTBOX_DCLICK, self.OnbtnOk)
            self.list.SetSelection (0)
            self.list.SetFocus ()
            self.btnOk.SetDefault()

        def OnbtnOk (self, event):
            self.EndModal(1)

        def OnbtnCancel (self, event):
            self.EndModal(0)

    def OnSearchForTag(event, stag = ""):

        if stag == "":
            pos = DrFrame.txtDocument.GetCurrentPos()
            stag = DrFrame.txtDocument.GetTextRange(DrFrame.txtDocument.WordStartPosition(pos, 1), DrFrame.txtDocument.WordEndPosition(pos, 1))
            if stag == "" :
                answer = wx.MessageBox("No Word under Cursor!", "Continue?", wx.OK | wx.CANCEL | wx.ICON_QUESTION)
                if answer != wx.OK:
                    return

        if not DrFrame.CTags_Readed:
            if os.path.exists (DrFrame.CTags_CTagsLocation):
                DrFrame.SetStatusText ("Please Wait: Reading CTags File", 2)
                DrFrame.CTags_Readed = True
                f = open(DrFrame.CTags_CTagsLocation, 'r')
                DrFrame.CTags_tagtext = f.read()
                DrFrame.CTags_CurrentPointer = 0
                f.close()
                DrFrame.SetStatusText ("Reading CTags File done!", 2)
            else:
                DrFrame.ShowMessage("No tags file:%s found.\n\nCreate a new one and/or check in CTags Preferences" % DrFrame.CTags_CTagsLocation, "CTags")
                return


        u = re.compile('^' + stag + '.*$', re.MULTILINE)
        f = u.findall (DrFrame.CTags_tagtext)
        if len (f) > 1:
            g = f[:]
            s = re.compile('\t(.*?)\t(.*?)/\^(.*?)/', re.MULTILINE)
            for i in range (len (g)):
                h = s.search (g[i])
                if h:
                    g[i] = stag + " " +h.groups ()[0]
                else:
                    g[i] = ""

            dlg = MulitpleSelectiondlg(DrFrame, g)
            if dlg.ShowModal() == 0:
                return
            if not dlg.list.GetSelections():
                return
            f = [f[dlg.list.GetSelections()[0]]]

        #isn't that an easy reg string?
        if not f:
            drScrolledMessageDialog.ShowMessage(DrFrame, "'%s' not found" % stag, "CTags")
            return

        s = re.compile('\t(.*?)\t(.*?)/\^(.*?)/', re.MULTILINE)
        g = s.search (f[0])
        if not g:
            drScrolledMessageDialog.ShowMessage(DrFrame, "No Tag found for '%s'" % stag, "CTags")
            return

        basepath = os.path.split (DrFrame.CTags_CTagsLocation) [0]
        b = g.groups() [0]
        b = os.path.join(basepath, b)
        if DrFrame.PLATFORM_IS_GTK:
            pass
            #b = b + '/' + g.groups() [0]
        else:
            #b = os.path.split (DrFrame.CTags_CTagsLocation) [0]
            #b = b + g.groups() [0][1:]
            b = b.replace('\\', '/')

        DrFrame.CTags_CurrentPointer = 0
        toadd = [[DrFrame.txtDocument.filename], [DrFrame.txtDocument.GetCurrentPos()]]
        DrFrame.CTags_LastPos[DrFrame.CTags_CurrentPointer] = toadd
        DrFrame.OpenOrSwitchToFile(b, editRecentFiles=False)

        #todo: better solution
        DrFrame.txtDocument.Finder.findtext = g.groups() [2][:-1]
        #save and restore flags?
        DrFrame.txtDocument.Finder.targetEnd = DrFrame.txtDocument.GetLength()
        DrFrame.txtDocument.Finder.targetStart = 0
        DrFrame.txtDocument.Finder.RE = False
        DrFrame.txtDocument.Finder.findpos = 0
        DrFrame.txtDocument.Finder.lastposition = 0
        DrFrame.txtDocument.Finder.findflags = wx.stc.STC_FIND_MATCHCASE
        DrFrame.txtDocument.SetCurrentPos(0)
        DrFrame.OnMenuFindNext(event)

        #go direct to searched word
        DrFrame.txtDocument.SetCurrentPos(DrFrame.txtDocument.GetSelectionStart())
        DrFrame.txtDocument.Finder.lastposition = 0
        DrFrame.txtDocument.Finder.findtext = stag
        DrFrame.OnMenuFindNext(event)
        DrFrame.txtDocument.SetSelection (DrFrame.txtDocument.GetSelectionStart(), DrFrame.txtDocument.GetSelectionStart())

        DrFrame.CTags_CurrentPointer += 1
        toadd = [[DrFrame.txtDocument.filename], [DrFrame.txtDocument.GetCurrentPos()]]
        DrFrame.CTags_LastPos[DrFrame.CTags_CurrentPointer] = toadd

        #begrenzen
        if DrFrame.CTags_CurrentPointer >= MAX_HIST:
            DrFrame.CTags_CurrentPointer = MAX_HIST - 1
            DrFrame.CTags_LastPos = DrFrame.CTags_LastPos [1:] + []

    def OnSearchForTagManually(event):
        entry = ""
        while True:
            dlg = wx.TextEntryDialog(DrFrame, "Search For Tag", "CTags: Search Tag Manually")
            if dlg.ShowModal() == wx.ID_OK:
                entry = dlg.GetValue()
            else:
                break
            dlg.Destroy()
            if entry != "":
                break
        if entry != "":
            OnSearchForTag (None, entry)

    def OnSearchTagBackward(self):
        if not DrFrame.CTags_Readed:
            drScrolledMessageDialog.ShowMessage(DrFrame, "Search Tag before!", "CTags")
            return


        if DrFrame.CTags_CurrentPointer > 0:
            DrFrame.CTags_CurrentPointer -= 1
            filename = DrFrame.CTags_LastPos[DrFrame.CTags_CurrentPointer][0]
            pos = DrFrame.CTags_LastPos[DrFrame.CTags_CurrentPointer][1]

            alreadyopen = map(lambda x: x.filename, DrFrame.txtDocumentArray)
            if filename[0] in alreadyopen:
                i = alreadyopen.index(filename[0])
                DrFrame.setDocumentTo(i)
                DrFrame.txtDocument.SetSelectionStart(int (pos[0]))
                DrFrame.txtDocument.SetSelectionEnd(int (pos[0]))
                DrFrame.txtDocument.EnsureCaretVisible()
            else:
                pass
        else:
            drScrolledMessageDialog.ShowMessage(DrFrame, "Begin Reached", "CTags")

    def OnSearchTagForward(self):
        if not DrFrame.CTags_Readed:
            drScrolledMessageDialog.ShowMessage(DrFrame, "Search Tag before!", "CTags")
            return
        if DrFrame.CTags_CurrentPointer < MAX_HIST - 1 and DrFrame.CTags_CurrentPointer <= (len (DrFrame.CTags_LastPos)) - 1:

            DrFrame.CTags_CurrentPointer += 1

            try:
                filename = DrFrame.CTags_LastPos[DrFrame.CTags_CurrentPointer][0]
            except:
                return
            pos = DrFrame.CTags_LastPos[DrFrame.CTags_CurrentPointer][1]

            alreadyopen = map(lambda x: x.filename, DrFrame.txtDocumentArray)
            if filename[0] in alreadyopen:
                i = alreadyopen.index(filename[0])
                DrFrame.setDocumentTo(i)
                DrFrame.txtDocument.SetSelectionStart(int (pos[0]))
                DrFrame.txtDocument.SetSelectionEnd(int (pos[0]))
                DrFrame.txtDocument.EnsureCaretVisible()
            else:
                pass
        else:
            drScrolledMessageDialog.ShowMessage(DrFrame, "End Reached", "CTags")



    def OnRefreshTagFile(self):

        answer = wx.MessageBox("Refresh CTags File takes longer time!\n\nYou can scan manually for example:\n \
/usr/bin/ctags -R -N --sort=yes /usr/local/include <ctags location dir>", "Refresh CTags File?", wx.OK | wx.CANCEL | wx.ICON_QUESTION)
        if answer == wx.OK:

            old_dir = os.getcwd()
            npath = os.path.split (DrFrame.CTags_CTagsFirstDir)[0]
            os.chdir(npath)

            #create new and load again
            DrFrame.SetStatusText ("Refreshing CTags File", 2)
            if os.path.exists (DrFrame.CTags_CTagsExeLocation):
                command = "%s -R -N --sort=yes %s %s" % (DrFrame.CTags_CTagsExeLocation, DrFrame.CTags_CTagsFirstDir, DrFrame.CTags_CTagsSecondDir)
                #print command
                #os.system("%s -R -N --sort=yes /usr/local/include %s" % (DrFrame.CTags_CTagsExeLocation, npath))
                os.system(command)
                #ctags -R -N --sort=yes /usr/local/include ~/workspace
            else:
                DrFrame.ShowMessage("Exe File %s does not exist\nPlease check Preferences" % DrFrame.CTags_CTagsExeLocation, "CTags Error Refreshing")

            os.chdir(old_dir)

            f = open(DrFrame.CTags_CTagsLocation, 'r')

            DrFrame.CTags_tagtext = f.read()
            f.close()

            DrFrame.SetStatusText ("CTags File refreshing done!", 2)

    ###########################################################################

    DrFrame.CTags_CTagsExeLocation = ''
    DrFrame.CTags_CTagsLocation = ''
    DrFrame.CTags_CTagsFirstDir = ''
    DrFrame.CTags_CTagsSecondDir = ''
    DrFrame.CTags_LastPos = []
    for i in range (MAX_HIST - 1):
        DrFrame.CTags_LastPos.append ([])

    if os.path.exists(os.path.join(DrFrame.pluginspreferencesdirectory, "CTags.preferences.dat")):
        f = open(os.path.join(DrFrame.pluginspreferencesdirectory, "CTags.preferences.dat"), 'r')
        text = f.read()
        f.close()

        DrFrame.CTags_CTagsExeLocation = drPrefsFile.GetPrefFromText(DrFrame.CTags_CTagsExeLocation, text, "ctags.CTagsExeLocation", False)
        DrFrame.CTags_CTagsLocation = drPrefsFile.GetPrefFromText(DrFrame.CTags_CTagsLocation, text, "ctags.CTagsLocation", False)
        DrFrame.CTags_CTagsFirstDir = drPrefsFile.GetPrefFromText(DrFrame.CTags_CTagsFirstDir, text, "ctags.CTagsFirstDir", False)
        DrFrame.CTags_CTagsSecondDir = drPrefsFile.GetPrefFromText(DrFrame.CTags_CTagsSecondDir, text, "ctags.CTagsSecondDir", False)
        #print DrFrame.CTags_CTagsSecondDir

        DrFrame.CTags_Readed = False


        ID_SEARCHFORTAG = DrFrame.GetNewId()
        ID_SEARCHFORTAGMANUALLY = DrFrame.GetNewId()
        ID_SEARCHTAGBACKWARD = DrFrame.GetNewId()
        ID_SEARCHTAGFORWARD = DrFrame.GetNewId()
        ID_REFRESHTAGFILE = DrFrame.GetNewId()


        DrFrame.Bind(wx.EVT_MENU, OnSearchForTag, id = ID_SEARCHFORTAG)
        DrFrame.Bind(wx.EVT_MENU, OnSearchForTagManually, id = ID_SEARCHFORTAGMANUALLY)
        DrFrame.Bind(wx.EVT_MENU, OnSearchTagBackward, id = ID_SEARCHTAGBACKWARD)
        DrFrame.Bind(wx.EVT_MENU, OnSearchTagForward, id = ID_SEARCHTAGFORWARD)
        DrFrame.Bind(wx.EVT_MENU, OnRefreshTagFile, id = ID_REFRESHTAGFILE)

        DrFrame.AddPluginFunction("CTags", "Search For Tag", OnSearchForTag)
        DrFrame.AddPluginFunction("CTags", "Search For Tag Manually", OnSearchForTagManually)
        DrFrame.AddPluginFunction("CTags", "Search Tag Backward", OnSearchTagBackward)
        DrFrame.AddPluginFunction("CTags", "Search Tag Forward", OnSearchTagForward)
        DrFrame.AddPluginFunction("CTags", "Refresh Tag File", OnRefreshTagFile)

        DrFrame.LoadPluginShortcuts("CTags")
        ctagsmenu = wx.Menu()
        ctagsmenu.Append(ID_SEARCHFORTAG, DrFrame.GetPluginMenuLabel("CTags", "Search For Tag", "Search For Tag"))
        ctagsmenu.Append(ID_SEARCHFORTAGMANUALLY, DrFrame.GetPluginMenuLabel("CTags", "Search For Tag Manually", "Search For Tag Manually"))
        ctagsmenu.Append(ID_SEARCHTAGBACKWARD, DrFrame.GetPluginMenuLabel("CTags", "Search Tag Backward", "Search For Tag Backward"))
        ctagsmenu.Append(ID_SEARCHTAGFORWARD, DrFrame.GetPluginMenuLabel("CTags", "Search Tag Forward", "Search For Tag Forward"))
        ctagsmenu.Append(ID_REFRESHTAGFILE, DrFrame.GetPluginMenuLabel("CTags", "Refresh Tag File", "Refresh Tag File"))

        DrFrame.searchmenu.AppendSeparator()
        DrFrame.searchmenu.AppendMenu(DrFrame.GetNewId(), "&CTags", ctagsmenu)
