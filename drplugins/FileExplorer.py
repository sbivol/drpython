#   Programmer: Daniel Pozmanter
#   E-mail:     drpython@bluebottle.com
#   Note:       You must reply to the verification e-mail to get through.
#
#   Copyright 2003-2004 Daniel Pozmanter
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
#File Explorer
#Version: 0.0.0, 29.11.2010:

import wx, wx.lib.dialogs
import os.path, re
import drFindReplaceDialog
import drPrefsFile

def OnAbout(DrFrame):
  AboutString = """File Exlorer:

Version: 0.0.0

By Franz Steinhaeusler
Released under the GPL.

"""
  d = wx.lib.dialogs.ScrolledMessageDialog(DrFrame, AboutString, "About")
  d.ShowModal()
  d.Destroy()

class FileExplorerPanel(wx.Panel):
  def __init__(self, parent, id, position, stc):
    wx.Panel.__init__(self, parent, id)

    self.stc = stc

    self.ID_GENERICDIRCONTROL = 11001
    self.ID_CLOSE = 11002

    self.theSizer = wx.BoxSizer(wx.VERTICAL)

#    self.dirControl = wx.GenericDirCtrl(self, self.ID_GENERICDIRCONTROL, size=(200,225), style=0)
    self.dirControl = wx.GenericDirCtrl(self, self.ID_GENERICDIRCONTROL, size=(200,225), style=wx.DIRCTRL_SHOW_FILTERS,
                                filter="All files (*.*)|*.*|cpp files (*.cpp  *.h)|*.cpp;*.h;*.c")

    self.theSizer.Add(self.dirControl, 9, wx.EXPAND)

    self.bSizer = wx.BoxSizer(wx.HORIZONTAL)
    self.btnClose = wx.Button(self, self.ID_CLOSE, "&Close")
    self.bSizer.Add(self.btnClose, 0,  wx.SHAPED | wx.ALIGN_RIGHT)

    self.theSizer.Add(self.bSizer, 0, wx.EXPAND)

    self.position = position

    self.parent = parent

    #drMainPanel
    self.panelparent = parent.GetGrandParent().GetParent()
    self.drframe = self.panelparent.GetParent()

    self.SetAutoLayout(True)
    self.SetSizer(self.theSizer)

    self.Bind(wx.EVT_BUTTON, self.OnbtnClose, id=self.ID_CLOSE)
    #self.Bind(wx.EVT_LISTBOX_DCLICK, self.OnResult, id=self.ID_RESULTS)
    self.dirControl.Bind(wx.EVT_TREE_ITEM_ACTIVATED, self.OnResult)#, id=self.ID_GENERICDIRCONTROL)

  def ClrOldResults(self):
    self.Results = []


  def OnbtnClose(self, event):
    self.stc.FileExplorer = None
    self.panelparent.ClosePanel(self.position, self.Index)

  def OnResult(self, event):
    #print self.dirControl.GetDefaultPath()
    file = self.dirControl.GetPath()
    #print file
    if os.path.isfile(file):
      self.drframe.OpenOrSwitchToFile(file)

    #print self.dirControl.GetFilePath()
#        self.OpenOrSwitchToFile(pluginfile)

def OnPreferences(DrFrame):
  d = wx.SingleChoiceDialog(DrFrame, "Select default position:", "Preferences: File Explorer", ["Left Panel", "Right Panel", "Top Panel", "Bottom Panel"], wx.CHOICEDLG_STYLE)
  d.SetSize((250, 250))
  if d.ShowModal() == wx.ID_OK:
    DrFrame.FileExplorerPanelPositon = d.GetSelection()
    f = open(os.path.join(DrFrame.pluginspreferencesdirectory, "FileExplorer.preferences.dat"), 'w')
    f.write("<fileexplorer.position>" + str(DrFrame.FileExplorerPanelPositon) + "</fileexplorer.position>")
    f.close()
  d.Destroy()

def Plugin(DrFrame):
  DrFrame.FileExplorer = None

  #Preferences
  #0 = Right, 1 = Left
  DrFrame.FileExplorerPanelPositon = 0

  if os.path.exists(os.path.join(DrFrame.pluginspreferencesdirectory, "FileExplorer.preferences.dat")):
    f = open(os.path.join(DrFrame.pluginspreferencesdirectory, "FileExplorer.preferences.dat"), 'r')
    text = f.read()
    f.close()
    DrFrame.FileExplorerPanelPositon = drPrefsFile.GetPrefFromText(DrFrame.FileExplorerPanelPositon, text, "fileexplorer.position", True)

  #End Preferences

  def OnFileExplorer(event):
    stc = DrFrame.txtDocument
    try:
      x = stc.FileExplorer
    except:
      stc.FileExplorer = None

    if not stc.FileExplorer:
      target, i = DrFrame.mainpanel.GetTargetNotebookPage(DrFrame.FileExplorerPanelPositon, "FileExplorer")
      stc.FileExplorer = FileExplorerPanel(target, -1, DrFrame.FindAllPanelPositon, stc)
      stc.FileExplorer.Index = i
      DrFrame.currentpage.OnSize(None)
      target.SetPanel(stc.FileExplorer)
      DrFrame.mainpanel.ShowPanel(stc.FileExplorer.position, stc.FileExplorer.Index, True)
      stc.FileExplorer.dirControl.ShowHidden(True)
      fname = DrFrame.txtDocument.filename
      if fname:
        #stc.FileExplorer.dirControl.SetDefaultPath(fname)
        print fname
        stc.FileExplorer.dirControl.SetPath(fname)
        #stc.FileExplorer.dirControl.GetTreeCtrl().ScrollTo(stc.FileExplorer.dirControl.GetTreeCtrl().GetSelection())
        #stc.FileExplorer.dirControl.GetTreeCtrl().EnsureVisible(stc.FileExplorer.dirControl.GetTreeCtrl().GetSelection())
        wx.CallAfter(stc.FileExplorer.dirControl.GetTreeCtrl().ScrollTo, stc.FileExplorer.dirControl.GetTreeCtrl().GetSelection())
        #wx.CallAfter(stc.FileExplorer.dirControl.GetTreeCtrl().EnsureVisible, stc.FileExplorer.dirControl.GetTreeCtrl().GetSelection())

  ID_FIND_ALL = DrFrame.GetNewId()

  DrFrame.Bind(wx.EVT_MENU, OnFileExplorer, id=ID_FIND_ALL)

  DrFrame.AddPluginFunction("FileExplorer", "File Explorer", OnFileExplorer)

  DrFrame.LoadPluginShortcuts("FileExplorer")

  DrFrame.searchmenu.AppendSeparator()
  DrFrame.searchmenu.Append(ID_FIND_ALL, DrFrame.GetPluginMenuLabel("FileExplorer", "File Explorer", "File Explorer"))
