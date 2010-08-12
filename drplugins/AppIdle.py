#   Programmer:  Franz Steinhaeusler
#   E-mail:      francescoa@users.sourceforge.net
#   Note:        Initial Release 06/01/2004
#
#   Copyright 2005 Franz Steinhaeusler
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
#AppIdle


import wx
import os
import time

def OnAbout(DrFrame):
    Version = "0.0.0"
    NameAndVersion = "AppIdle\nVersion: " + Version + "\n"
    AboutString = NameAndVersion + "By Franz Steinhaeusler\n\nReleased under the GPL."
    d = DrFrame.ShowMessage (AboutString, "About")

def OnHelp(DrFrame):
    d = DrFrame.ShowMessage ("AppIdle", "Help")

#class AppIdlePrefsDialog(wx.Dialog):
#
#    def __init__(self, parent, id):
#
#        wx.Dialog.__init__(self, parent, id, "AppIdle", wx.Point(50, 50), \
#                        (300, 130), wx.DEFAULT_DIALOG_STYLE | wx.MAXIMIZE_BOX | wx.THICK_FRAME | wx.RESIZE_BORDER)
#
#        self.parent = parent
#        self.chkappidleactive = wx.CheckBox(self, -1, "AppIdle Active", pos = (20, 20))
#        self.chkappidleactive.SetValue(self.parent.AppIdle_AllowAppIdle)
#
#        self.btnCancel = wx.Button(self, wx.ID_CANCEL, "&Close", size = (90, 23), pos = (20, 70))
#        self.btnSave = wx.Button(self, wx.ID_OK, "&Save", size = (90, 23), pos = (140, 70))
#        self.btnCancel.SetDefault()
#        self.Bind(wx.EVT_BUTTON,  self.OnbtnClose, id = wx.ID_CANCEL)
#        self.Bind(wx.EVT_BUTTON,  self.OnbtnSave, id = wx.ID_OK)
#        self.chkappidleactive.Bind(wx.EVT_CHECKBOX, self.OnChangeState)
#
#    def OnbtnClose(self, event):
#        self.EndModal(0)
#
#    def OnChangeState(self, event):
#        self.parent.AppIdle_AllowAppIdle = event.IsChecked()
#        #print self.parent.AppIdle_AllowAppIdle
#        event.Skip()
#
#    def OnbtnSave (self, event):
#        self.parent.AppIdle_AllowAppIdle = int(self.chkappidleactive.GetValue())
#        f = file(self.parent.pluginspreferencesdirectory + "/CleanUpFile.preferences.dat", 'w')
#        f.write("<appidle.appidleactive>" + str(self.parent.AppIdle_AllowAppIdle) + "</appidle.appidleactive>\n")
#        f.close()

#def OnPreferences(DrFrame):
#    d = AppIdlePrefsDialog(DrFrame, -1)
#    d.ShowModal()
#    d.Destroy()


def Plugin(DrFrame):

    def OnAppIdle(event):
        #print "on appidle"
        #print DrFrame.AppIdle_counter, DrFrame, wx.GetApp()
        if DrFrame.AppIdle_AllowAppIdle:
          #if not DrFrame.AppIdle_ignoreevent:
          if 1:
              DrFrame.AppIdle_counter += 1
              if DrFrame.AppIdle_counter % 6 == 0:
                  #print "myappidle"
                  ## possibility 1
                  ind = DrFrame.LoadedPlugins.index("PositionMarker")
                  DrFrame.PluginModules[ind].GeneratePosList(DrFrame)
                  #DrDocument.AddText(str(DrFrame.PositionMarker_GeneratePosListPositionMarkList))
                  ## end possibility 1

                  ## possibility 2
                  #import PositionMarker
                  ##PositionMarker.OnAbout(DrFrame)
                  #PositionMarker.GeneratePosList(DrFrame)
                  ##DrDocument.AddText(str(DrFrame.PositionMarker_GeneratePosListPositionMarkList))
                  ## end possibility 2

                  if DrFrame.Positiontestcounter != len(DrFrame.PositionMarker_GeneratePosListPositionMarkList):
                        DrFrame.AppIdle_ignoreevent = True
                        oldpositiontestcounter = DrFrame.Positiontestcounter
                        DrFrame.Positiontestcounter = len(DrFrame.PositionMarker_GeneratePosListPositionMarkList)
                        if DrFrame.Positiontestcounter == 0:
                            wx.MessageBox("Length changed from %d to %d" % (oldpositiontestcounter,
                                len(DrFrame.PositionMarker_GeneratePosListPositionMarkList)), "Attention Posititionmarker")
                        DrFrame.AppIdle_ignoreevent = False #avoid blocking this with messageboxes

        DrFrame.AppIdle_OnIdle(event)
        event.Skip()

    def OnSwitchOffAppIdle (event):
        DrFrame.AppIdle_AllowAppIdle = False
        #print "not allow app idle", DrFrame.AppIdle_counter
        event.Skip()

    app = wx.GetApp()
    DrFrame.AppIdle_OnIdle = app.OnIdle
    app.OnIdle = OnAppIdle
    DrFrame.AppIdle_AllowAppIdle = True

    DrFrame.Positiontestcounter = 0
    DrFrame.AppIdle_counter = 0
    DrFrame.AppIdle_ignoreevent = False
    DrFrame.OnSwitchOffAppIdle = OnSwitchOffAppIdle

    DrFrame.Bind(wx.EVT_CLOSE, DrFrame.OnSwitchOffAppIdle)
