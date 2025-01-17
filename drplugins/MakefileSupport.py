# -*- coding: utf-8 -*-
# Programmer: Franz Steinhaeusler
#
# Distributed under the terms of the GPL (GNU Public License)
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

#Makefile Support

#different outputs in prompt

#example traceback
#self.reTFilename = re.compile('\".*\"')
#self.reTLinenumber = re.compile('line \d+')
#only to compare: traceback:
#"  File "/home/franz/bin/DrPython/drPrompt.py", line 410"


#example pychecker
#/usr/lib/python2.6/dist-packages/wx-2.8-gtk2-unicode/wx/_core.py:11226: No method arguments, should have self as argument
#    pos = line.find (': ')
#    if pos > -1:
#        s = line[:pos]
#        split = s.rsplit(':', 1)

#for here
# "screen.cpp:672: error: ....."
#playgame.cpp:42: warning: unused parameter gameevent

#bingo/hold.cpp:89: error: ...
#bingo/hold.cpp: At global scope:
#bingo/hold.cpp:249: warning: un


#Version: 0.0.1, 21.07.2009:

import sys, os.path
import wx, wx.lib.dialogs
import drPrefsFile
#from drPreferences import drPreferences

def MsgBox (window, string):
    wx.MessageBox(window, string, 'Makefile Support', wx.OK)

def OnAbout(DrFrame):
    NameAndVersion = "Makefile Support:\n\nVersion: 0.0.1\n"
    AboutString = NameAndVersion + "By Franz Steinhaeusler."
    d = wx.lib.dialogs.ScrolledMessageDialog(DrFrame, AboutString, "About")
    d.ShowModal()
    d.Destroy()

def OnHelp(DrFrame):
    HelpString = "Help\n"
    HelpString = HelpString
    d = wx.lib.dialogs.ScrolledMessageDialog(DrFrame, HelpString, "Help")
    d.ShowModal()
    d.Destroy()

#def OnPreferences(DrFrame):
#    DrFrame.ShowMessage('Current Makefile is: %s' % DrFrame.makefilelocation)
#    dlg = wx.DirDialog(DrFrame, "Select Makefile Path")
#    if dlg.ShowModal() == wx.ID_OK:
#        DrFrame.MakefileSupport_makefilelocation = dlg.GetPath()
#        f = open(os.path.join(DrFrame.pluginspreferencesdirectory, "Makefile.preferences.dat"), 'w')
#        f.write("<Makefile.Location>" + DrFrame.MakefileSupport_makefilelocation + "</Makefile.Location>")
#        f.close()
#    dlg.Destroy()

class ComboBoxEntryDialog(wx.Dialog):

    """ComboBoxEntryDialog."""
    def __init__(self, parent, title="ComboBoxEntryDialog", size=wx.DefaultSize, choices=[]):
        """Create the ComboBoxEntryDialog."""
        wx.Dialog.__init__(self, parent, -1, title=title,
                           style=wx.DEFAULT_DIALOG_STYLE|wx.MAXIMIZE_BOX|wx.THICK_FRAME|wx.RESIZE_BORDER)
        self.cb = cb = wx.ComboBox(self, choices=choices)
        btnCancel = wx.Button(self, wx.ID_CANCEL, "&Cancel")
        #btnEdit = wx.Button(self, wx.ID_EDIT, "&Edit")
        btnOk = wx.Button(self, wx.ID_OK, "&Ok")
        self.Bind(wx.EVT_BUTTON, self.OnbtnClose, id=wx.ID_CANCEL)
        #self.Bind(wx.EVT_BUTTON, self.OnbtnEdit, id=wx.ID_EDIT)
        self.Bind(wx.EVT_BUTTON, self.OnbtnOk, id=wx.ID_OK)

        #save history button
        v_sizer = wx.BoxSizer (wx.VERTICAL)
        v_sizer.Add (cb, wx.ID_ANY, wx.GROW|wx.ALL, 5)

        line = wx.StaticLine (self, wx.ID_ANY,
          size=(20, -1), style=wx.LI_HORIZONTAL)

        v_sizer.Add (line, 0, wx.GROW|wx.ALL, 5)

        btn_sizer = wx.BoxSizer(wx.HORIZONTAL)

        btn_sizer.Add(wx.StaticText(self, -1, "  "), 0, wx.SHAPED | wx.ALIGN_RIGHT)
        btn_sizer.Add(btnCancel, 0, wx.SHAPED | wx.ALIGN_LEFT)
        #btn_sizer.Add(wx.StaticText(self, -1, "  "), 1, wx.SHAPED | wx.ALIGN_RIGHT)
        #btn_sizer.Add(btnEdit, 0, wx.SHAPED | wx.ALIGN_LEFT)
        btn_sizer.Add(wx.StaticText(self, -1, "  "), 1, wx.EXPAND)
        btn_sizer.Add(btnOk, 0, wx.SHAPED | wx.ALIGN_RIGHT)
        btn_sizer.Add(wx.StaticText(self, -1, "  "), 0, wx.SHAPED | wx.ALIGN_RIGHT)

        btnOk.SetDefault()

#        btn_sizer = wx.StdDialogButtonSizer()
#        btn_sizer.AddButton(btnEdit)
#        btn_sizer.AddButton(btnCancel)
#        btn_sizer.AddButton(btnOk)
#        btn_sizer.Realize()

        v_sizer.Add(btn_sizer, 0, wx.ALIGN_CENTER_HORIZONTAL|wx.ALL, 5)


        self.SetSizer(v_sizer)
        v_sizer.Fit(self)
        self.SetSize(size)
        self.SetFocus() #important gtk

    def OnbtnEdit(self, event):
        """Close the dialog."""
        self.EndModal(wx.ID_EDIT)

    def OnbtnClose(self, event):
        """Close the dialog."""
        self.EndModal(wx.ID_CANCEL)

    def OnbtnOk (self, event):
        """Close the dialog."""
        self.EndModal(wx.ID_OK)

    def SetHistory(self, items):
        self.cb.SetItems(items)

    def AppendHistory(self, newitem, items):
        print "1:", items
        while newitem in items:
            ind = items.index(newitem)
            items.pop(ind)
        items.insert(0, newitem)
        if len(items) > 20:
            items = items[:20]
        #print "2:", items, type (items)
        self.cb.SetItems(items)



def Plugin(DrFrame):

    def OnMakeFileGotoSelectedLine():
        line = DrFrame.txtPrompt.GetLine(DrFrame.txtPrompt.GetCurrentLine())

        #info on statustext (errors, warnings)
        text = DrFrame.txtPrompt.GetText()
        errors = text.count(": error: ")
        warnings = text.count(": warning: ")
        DrFrame.SetStatusText ("Errors: %d Warnings: %d; Current Makefile is in '%s'." % (errors, warnings, DrFrame.MakefileSupport_makefilelocation), 3)

        pos = line.find (': error: ')
        if pos == -1:
            pos = line.find (': warning: ')
        if pos > -1:
            DrFrame.txtPrompt.foundvalidline = True
            fn, ln, int_code = line[:pos].split(':')

            try:
                DrFrame.txtPrompt.gotolinenumber = int(ln) - 1
            except:
                DrFrame.txtPrompt.gotolinenumber = 0

            DrFrame.txtPrompt.gotofilename = os.path.join(os.getcwd(), fn)

            targets = []
            f = open(os.path.join(DrFrame.MakefileSupport_makefilelocation, 'Makefile'))
            mlines = f.readlines()
            f.close()
            for l in mlines:
                trgpos = l.find ('TARGETS = ')
                if trgpos > -1:
                  targets = l[trgpos+len('TARGETS = '):]

                  targets = targets.rstrip().split()
                  break

            if not targets:
                targets=[""]
            #    targets.append(DrFrame.MakefileSupport_makefilelocation)
            #    print DrFrame.MakefileSupport_makefilelocation

#            if targets:
            if 1:
                print targets
                foundfile = False
                for trg in targets:
                    testfile = os.path.join(DrFrame.MakefileSupport_makefilelocation, trg, fn)
                    print testfile
                    if os.path.exists(testfile):
                        DrFrame.txtPrompt.gotofilename = testfile
                        break
            #print DrFrame.txtPrompt.gotofilename
                    else:
                        for root, dirs, names in os.walk(os.path.join(DrFrame.MakefileSupport_makefilelocation, trg)):
                            if fn in names:
                                DrFrame.txtPrompt.gotofilename = os.path.join(root, fn)
                                print DrFrame.txtPrompt.gotofilename
                                break
                                #return os.path.join(root, filename)

    def OnMakefileSupport(event):

        if not DrFrame.MakefileSupport_makefilelocation:
            GetMakeFilesHistory()

        if not os.path.exists(DrFrame.MakefileSupport_makefilelocation):
            wx.MessageBox("Location of Makefile does not exist.\nPlease set it up first.", "DrPython", wx.OK | wx.ICON_EXCLAMATION)
        else:
            DrFrame.OnSaveAll(None)
            saveddir = os.getcwd()

            os.chdir(DrFrame.MakefileSupport_makefilelocation) #fetch current path
            DrFrame.runcommand("make") #run make
            os.chdir(saveddir)
            DrFrame.SetStatusText("Make: " + DrFrame.MakefileSupport_makefilelocation, 3)

#    def OnMakefileCurrentDir(event):
#        curdir = os.path.dirname(DrFrame.txtDocument.filename)
#        makefile = os.path.join(curdir, "Makefile")
#        if not os.path.exists(makefile):
#            wx.MessageBox("Makefile in %s does not exist." % curdir, "DrPython", wx.OK | wx.ICON_EXCLAMATION)
#        else:
#            DrFrame.OnSaveAll(None)
#            #saveddir = os.getcwd()
#
#            #os.chdir(DrFrame.MakefileSupport_makefilelocation) #fetch current path
#            DrFrame.runcommand("make") #run make
#            #os.chdir(saveddir)
#            DrFrame.SetStatusText(makefile, 3)

    def GetMakeFilesHistory():
        if os.path.exists(DrFrame.MakefileSupport_datfile):
            f = open(DrFrame.MakefileSupport_datfile, 'r')
            text = f.read()
            f.close()

            DrFrame.MakefileSupport_makefilehistory = text.split('\n')
            if not DrFrame.MakefileSupport_makefilehistory[-1]:
                DrFrame.MakefileSupport_makefilehistory.pop()
            DrFrame.MakefileSupport_makefilelocation = DrFrame.MakefileSupport_makefilehistory[0]

    def OnMakefileSelect(event):
        dlg = ComboBoxEntryDialog(DrFrame, "Select Makefile", size=(400, -1))
        GetMakeFilesHistory()
        #    return True
        #else:
        dlg.SetHistory(DrFrame.MakefileSupport_makefilehistory)
        newval = DrFrame.MakefileSupport_makefilelocation
        dlg.cb.SetValue(newval)
        dlg.cb.SetMark(0, len(newval))
        result = dlg.ShowModal()
        if result == wx.ID_OK:
            DrFrame.MakefileSupport_makefilelocation = dlg.cb.GetValue()

            oldmakefilehistory = DrFrame.MakefileSupport_makefilehistory[:]
            dlg.AppendHistory(DrFrame.MakefileSupport_makefilelocation, DrFrame.MakefileSupport_makefilehistory)
            #save history
            if oldmakefilehistory != DrFrame.MakefileSupport_makefilehistory:
                f = file(DrFrame.MakefileSupport_datfile, 'w')
                for i in DrFrame.MakefileSupport_makefilehistory:
                    text = f.write(i + '\n')
                f.close()
            #return False
        dlg.Destroy()

    ID_MAKEFILE_SUPPORT = DrFrame.GetNewId()
#    ID_MAKEFILE_CURRENT_DIR = DrFrame.GetNewId()
    ID_MAKEFILE_SELECT = DrFrame.GetNewId()

    DrFrame.Bind(wx.EVT_MENU, OnMakefileSupport, id=ID_MAKEFILE_SUPPORT)
#    DrFrame.Bind(wx.EVT_MENU, OnMakefileCurrentDir, id=ID_MAKEFILE_CURRENT_DIR)
    DrFrame.Bind(wx.EVT_MENU, OnMakefileSelect, id=ID_MAKEFILE_SELECT)


    DrFrame.AddPluginFunction("MakefileSupport", "MakefileSupport", OnMakefileSupport)
#    DrFrame.AddPluginFunction("MakefileSupport", "MakefileCurrentDir", OnMakefileCurrentDir)
    DrFrame.AddPluginFunction("MakefileSupport", "MakefileSelect", OnMakefileSelect)

    DrFrame.LoadPluginShortcuts("MakefileSupport")

    DrFrame.programmenu.AppendSeparator()
    DrFrame.programmenu.Append(ID_MAKEFILE_SUPPORT, DrFrame.GetPluginMenuLabel("MakefileSupport", "MakefileSupport", "MakefileSupport"))
#    DrFrame.programmenu.Append(ID_MAKEFILE_CURRENT_DIR, DrFrame.GetPluginMenuLabel("MakefileSupport", "MakefileCurrentDir", "MakefileCurrentDir"))
    DrFrame.programmenu.Append(ID_MAKEFILE_SELECT, DrFrame.GetPluginMenuLabel("MakefileSupport", "MakefileSelect", "MakefileSelect"))

    DrFrame.PBind(DrFrame.EVT_DRPY_PROMPT_GOTO, OnMakeFileGotoSelectedLine)

    DrFrame.MakefileSupport_makefilelocation = ""
    DrFrame.MakefileSupport_makefilehistory = list()
    DrFrame.MakefileSupport_datfile = os.path.join(DrFrame.pluginsdatdirectory, "Makefilehistory.dat")
