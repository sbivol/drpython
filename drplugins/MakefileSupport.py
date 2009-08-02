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
from drPreferences import drPreferences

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
    
def OnPreferences(DrFrame):
    DrFrame.ShowMessage('Current Makefile is: %s' % DrFrame.makefilelocation)
    dlg = wx.DirDialog(DrFrame, "Select Makefile Path")
    if dlg.ShowModal() == wx.ID_OK:
        DrFrame.makefilelocation = dlg.GetPath()
        f = file(DrFrame.pluginspreferencesdirectory + "/Makefile.preferences.dat", 'w')
        f.write("<Makefile.Location>" + DrFrame.makefilelocation + "</Makefile.Location>")
        f.close()
    dlg.Destroy()

def Plugin(DrFrame):

    def OnMakeFileGotoSelectedLine():
        line = DrFrame.txtPrompt.GetLine(DrFrame.txtPrompt.GetCurrentLine())
        
        #info on statustext (errors, warnings)
        text = DrFrame.txtPrompt.GetText()
        errors = text.count(": error: ")
        warnings = text.count(": warning: ")
        DrFrame.SetStatusText ("Errors: %d Warnings: %d; Current Makefile is in '%s'." % (errors, warnings, DrFrame.makefilelocation), 2)
        
        pos = line.find (': error: ')
        if pos == -1:
            pos = line.find (': warning: ')
        if pos > -1:
            DrFrame.txtPrompt.foundvalidline = True
            fn, ln = line[:pos].split(':')

            try:
                DrFrame.txtPrompt.gotolinenumber = int(ln) - 1
            except:
                DrFrame.txtPrompt.gotolinenumber = 0
          
            DrFrame.txtPrompt.gotofilename = os.path.join(os.getcwd(), fn)

            targets = []
            f = file(os.path.join(DrFrame.makefilelocation, 'Makefile'))
            mlines = f.readlines()
            f.close()
            for l in mlines:
                trgpos = l.find ('TARGETS = ')
                if trgpos > -1:
                  targets = l[trgpos+len('TARGETS = '):]
                  
                  targets = targets.rstrip().split()
                  break
            
            if targets:
                #print targets
                foundfile = False
                for trg in targets:
                    testfile = os.path.join(DrFrame.makefilelocation, trg, fn)
                    if os.path.exists(testfile):
                        DrFrame.txtPrompt.gotofilename = testfile
                        break
            #print DrFrame.txtPrompt.gotofilename
            
    def OnGetMakfileDir():
        if os.path.exists(DrFrame.pluginspreferencesdirectory + "/Makefile.preferences.dat"):
            plugfile = DrFrame.pluginspreferencesdirectory + "/Makefile.preferences.dat"
            f = file(plugfile, 'r')
            text = f.read()
            f.close()
            DrFrame.makefilelocation = drPrefsFile.ExtractPreferenceFromText(text, "Makefile.Location")
            return True
        return False
    
    def OnMakefileSupport(event):
      
        if OnGetMakfileDir():
            if not os.path.exists(DrFrame.makefilelocation):
                wx.MessageBox("Location of Makefile does not exist.\nPlease set it up first.", "DrPython", wx.OK | wx.ICON_EXCLAMATION)
            else:
                DrFrame.OnSaveAll(None)
                saveddir = os.getcwd()

                os.chdir(DrFrame.makefilelocation) #fetch current path
                DrFrame.runcommand("make") #run make
                os.chdir(saveddir)
                DrFrame.SetStatusText(DrFrame.makefilelocation, 2)
        else:
            wx.MessageBox("Location of Makefile has not been set up.\nPlease set it up first.", "DrPython", wx.OK | wx.ICON_EXCLAMATION)
      
    ID_MAKEFILE_SUPPORT = DrFrame.GetNewId()

    DrFrame.Bind(wx.EVT_MENU, OnMakefileSupport, id=ID_MAKEFILE_SUPPORT)

    DrFrame.AddPluginFunction("MakefileSupport", "MakefileSupport", OnMakefileSupport)
    
    DrFrame.LoadPluginShortcuts('MakefileSupport')
    DrFrame.programmenu.AppendSeparator()
    DrFrame.programmenu.Append(ID_MAKEFILE_SUPPORT, DrFrame.GetPluginMenuLabel('MakefileSupport', 'MakefileSupport', 'MakefileSupport'))

    DrFrame.PBind(DrFrame.EVT_DRPY_PROMPT_GOTO, OnMakeFileGotoSelectedLine)

    DrFrame.makefilelocation = ""
    OnGetMakfileDir()
