#   Programmer:  Franz Steinhaeusler
#   E-mail:      francescoa@users.sourceforge.net
#   Note:        Initial Release 18/7/2004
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

#Version: 0.0.1:
# - no global variables, new DrFrame member variables in form of DrFrame.<PluginNme>_var

#Version: 0.0.2:
# - Added Popup function

#Version: 0.0.3, 08.04.2007.

#Version: 0.0.4, 02.03.2010
#some new functions for global access for positionmarks (also next and previous)

#Plugin
#PositionMarker

#This plugin allows to to set, clear, goto next, goto previous and clear all position markers.

import os
import wx

import drScrolledMessageDialog
from drSingleChoiceDialog import drSingleChoiceDialog


def OnAbout(DrFrame):
    Version = "0.0.4"
    NameAndVersion = "PositionMarker:\n\nVersion: " + Version + "\n"
    AboutString = NameAndVersion + "By Franz Steinhaeusler\n\nReleased under the GPL."
    drScrolledMessageDialog.ShowMessage(DrFrame, AboutString, "About")

def OnHelp(DrFrame):
    drScrolledMessageDialog.ShowMessage(DrFrame, "Set and get postions in text.", "Help")


def RestorePosListCurrentFile (DrFrame):
    for lineNo in DrFrame.PositionMarker_GeneratePosListPositionMark:
        DrFrame.txtDocument.MarkerAdd(lineNo, DrFrame.PositionMarker_BOOKMARKNUMBER)

def SavePosListCurrentFile (DrFrame):
    DrFrame.PositionMarker_GeneratePosListPositionMark = list()
    lineNo = -2
    while True:
        lineNo = DrFrame.txtDocument.MarkerNext(lineNo + 1, DrFrame.PositionMarker_BOOKMARKMASK)
        if lineNo == -1:
            break
        else:
            #DrFrame.PositionMarker_GeneratePosListPositionMark.append (DrFrame.txtDocument.filename + ";" + str(lineNo + 1))
            DrFrame.PositionMarker_GeneratePosListPositionMark.append (lineNo)

def GeneratePosList (DrFrame):
    #wx.MessageDialog(DrFrame, "aaa", "b", wx.ICON_EXCLAMATION).ShowModal()
    DrFrame.PositionMarker_GeneratePosListPositionMarkList = list()
    for document in DrFrame.txtDocumentArray:
        lineNo = -2
        if document.filename:
            while True:
                lineNo = document.MarkerNext(lineNo + 1, DrFrame.PositionMarker_BOOKMARKMASK)
                if lineNo == -1:
                    # goto next file
                    break
                else:
                    #append
                    #positionmarkentry = list()
                    #positionmarkentry.append(document.filename)
                    #positionmarkentry.append(lineNo)
                    #DrFrame.GeneratePosListPositionMarkList.append (positionmarkentry)
                    DrFrame.PositionMarker_GeneratePosListPositionMarkList.append (document.filename + " " + str(lineNo + 1))


def Plugin(DrFrame):

    DrFrame.PositionMarker_BOOKMARKMASK = 4
    #DrFrame.PositionMarker_BOOKMARKMASK = 4 must be four; else it doesn't work; curious
    DrFrame.PositionMarker_BOOKMARKNUMBER = 2

    def OnTogglePositionMarker (event):
        DrFrame.txtDocument.MarkerDefine(DrFrame.PositionMarker_BOOKMARKNUMBER, wx.stc.STC_MARK_ARROW, 'blue', 'blue')
        #reason: each file has its DrFrame.txtDocument object
        #therefore it should be initalised

        lineNo = DrFrame.txtDocument.GetCurrentLine()
        if DrFrame.txtDocument.MarkerGet(lineNo) & DrFrame.PositionMarker_BOOKMARKMASK:
            DrFrame.txtDocument.MarkerDelete(lineNo, DrFrame.PositionMarker_BOOKMARKNUMBER)
            DrFrame.SetStatusText("Position marker cleared at line %s"% str(lineNo+1), 2)
        else:
            DrFrame.txtDocument.MarkerAdd(lineNo, DrFrame.PositionMarker_BOOKMARKNUMBER)
            DrFrame.SetStatusText("Position marker added at line %s"% str(lineNo+1), 2)

    def OnGotoNextPositionMarker (event):
        lineNo = DrFrame.txtDocument.GetCurrentLine()
        newLineNo = DrFrame.txtDocument.MarkerNext(lineNo + 1, DrFrame.PositionMarker_BOOKMARKMASK)
        if newLineNo != -1:
            DrFrame.txtDocument.GotoLine(newLineNo)
        else:
            lineNo = DrFrame.txtDocument.GetLineCount()
            newLineNo = DrFrame.txtDocument.MarkerNext(0, DrFrame.PositionMarker_BOOKMARKMASK)
            if newLineNo != -1:
                DrFrame.txtDocument.GotoLine(newLineNo)
        DrFrame.txtDocument.ScrollToLine(newLineNo - 10) #DrFrame.txtDocument.LinesOnScreen ()/ 2 )
        DrFrame.txtDocument.EnsureVisible(newLineNo)
        DrFrame.txtDocument.EnsureCaretVisible()

    def OnGotoPreviousPositionMarker (event):
        lineNo = DrFrame.txtDocument.GetCurrentLine()
        newLineNo = DrFrame.txtDocument.MarkerPrevious(lineNo - 1, DrFrame.PositionMarker_BOOKMARKMASK)
        if newLineNo != -1:
            DrFrame.txtDocument.GotoLine(newLineNo)
        else:
            lineNo = DrFrame.txtDocument.GetLineCount()
            newLineNo = DrFrame.txtDocument.MarkerPrevious(lineNo, DrFrame.PositionMarker_BOOKMARKMASK)
            if newLineNo != -1:
                DrFrame.txtDocument.GotoLine(newLineNo)
        DrFrame.txtDocument.ScrollToLine(newLineNo - 10) #DrFrame.txtDocument.LinesOnScreen ()/ 2 )
        DrFrame.txtDocument.EnsureVisible(DrFrame.txtDocument.GetCurrentLine())
        DrFrame.txtDocument.EnsureCaretVisible()

    def OnClearAllPositionMarkers (event):
        DrFrame.txtDocument.MarkerDeleteAll(DrFrame.PositionMarker_BOOKMARKNUMBER)

    def SwitchToPositionMarker(entry):
        findrightindex = entry.rfind(" ")
        if findrightindex != -1:

            filename = entry[:findrightindex]
            linenr = int (entry[findrightindex+1:])
            #print entrynr, " ", filename, " ", linenr

            DrFrame.OpenOrSwitchToFile(filename)

            DrFrame.txtDocument.GotoLine(linenr - 1)
            DrFrame.txtDocument.ScrollToLine(linenr -1 - 10) #DrFrame.txtDocument.LinesOnScreen ()/ 2 )
            DrFrame.txtDocument.EnsureVisible(DrFrame.txtDocument.GetCurrentLine())
            DrFrame.txtDocument.EnsureCaretVisible()
            DrFrame.SetStatusText("Global Position marker set to '%s' line: '%d (%d/%d)"
                                    % (os.path.basename(filename), linenr, DrFrame.PositionMarker_CurPosListPtr + 1,
                                    len(DrFrame.PositionMarker_GeneratePosListPositionMarkList))
                                   , 2)
        else:
            DrFrame.SetStatusText("Global Position marker set failed. Wrong format.", 2)


    def OnShowAllPositionMarkers (event):

        # collect bookmarks
        GeneratePosList(DrFrame)
        d = drSingleChoiceDialog(DrFrame, "Position List", DrFrame.PositionMarker_GeneratePosListPositionMarkList, sort=False)
        if DrFrame.PositionMarker_CurPosListPtr >= len(DrFrame.PositionMarker_GeneratePosListPositionMarkList):
            DrFrame.PositionMarker_CurPosListPtr = 0

        d.listChoices.Select(DrFrame.PositionMarker_CurPosListPtr)
        d.listChoices.Focus(DrFrame.PositionMarker_CurPosListPtr)

        #current selection setzen
        d.SetSize((550, 300))
        answer = d.ShowModal()
        d.Destroy()
        if answer == wx.ID_OK:
            #rfdind
            #entrynr = d.listChoices.GetFirstSelected()
            #print entrynr
            #DrFrame.PositionMarker_CurPosListPtr = entrynr

            DrFrame.PositionMarker_CurPosListPtr = DrFrame.PositionMarker_GeneratePosListPositionMarkList.index(d.GetStringSelection())
            #print DrFrame.PositionMarker_CurPosListPtr
            entry = d.GetStringSelection()
            SwitchToPositionMarker(entry)


    def OnGetNextGlobalPositionMarkers(event):
        #print DrFrame.PositionMarker_CurPosListPtr
        GeneratePosList(DrFrame)
        DrFrame.PositionMarker_CurPosListPtr += 1
        if DrFrame.PositionMarker_CurPosListPtr >= len(DrFrame.PositionMarker_GeneratePosListPositionMarkList):
            DrFrame.PositionMarker_CurPosListPtr = 0

        entry = DrFrame.PositionMarker_GeneratePosListPositionMarkList[DrFrame.PositionMarker_CurPosListPtr]

        SwitchToPositionMarker(entry)
        #print DrFrame.PositionMarker_CurPosListPtr


    def OnGetPreviousGlobalPositionMarkers(event):
        #print DrFrame.PositionMarker_CurPosListPtr
        GeneratePosList(DrFrame)
        DrFrame.PositionMarker_CurPosListPtr -= 1
        if DrFrame.PositionMarker_CurPosListPtr < 0:
            DrFrame.PositionMarker_CurPosListPtr = len(DrFrame.PositionMarker_GeneratePosListPositionMarkList) - 1

        #print DrFrame.PositionMarker_CurPosListPtr
        entry = DrFrame.PositionMarker_GeneratePosListPositionMarkList[DrFrame.PositionMarker_CurPosListPtr]
        #print entry
        SwitchToPositionMarker(entry)
        #print DrFrame.PositionMarker_CurPosListPtr


    ID_SETPOSITIONMARKER = DrFrame.GetNewId()
    ID_GOTONEXTPOSITIONMARKER = DrFrame.GetNewId()
    ID_GOTOPREVIOUSPOSITIONMARKER = DrFrame.GetNewId()
    ID_CLEARALLPOSITIONMARKER = DrFrame.GetNewId()
    ID_SHOWALLPOSITIONMARKER = DrFrame.GetNewId()
    ID_GETNEXTGLOBALPOSITIONMARKER = DrFrame.GetNewId()
    ID_GETPREVIOUSGLOBALPOSITIONMARKER = DrFrame.GetNewId()


    DrFrame.Bind(wx.EVT_MENU, OnTogglePositionMarker, id=ID_SETPOSITIONMARKER)
    DrFrame.Bind(wx.EVT_MENU, OnGotoNextPositionMarker, id=ID_GOTONEXTPOSITIONMARKER)
    DrFrame.Bind(wx.EVT_MENU, OnGotoPreviousPositionMarker, id=ID_GOTOPREVIOUSPOSITIONMARKER)
    DrFrame.Bind(wx.EVT_MENU, OnClearAllPositionMarkers, id=ID_CLEARALLPOSITIONMARKER)
    DrFrame.Bind(wx.EVT_MENU, OnShowAllPositionMarkers, id=ID_SHOWALLPOSITIONMARKER)
    DrFrame.Bind(wx.EVT_MENU, OnGetNextGlobalPositionMarkers, id=ID_GETNEXTGLOBALPOSITIONMARKER)
    DrFrame.Bind(wx.EVT_MENU, OnGetPreviousGlobalPositionMarkers, id=ID_GETPREVIOUSGLOBALPOSITIONMARKER)

    DrFrame.AddPluginShortcutFunction("PositionMarker", "Toggle Position Marker", OnTogglePositionMarker)
    DrFrame.AddPluginShortcutFunction("PositionMarker", "Goto Next Position Marker", OnGotoNextPositionMarker)
    DrFrame.AddPluginShortcutFunction("PositionMarker", "Goto Previous Position Marker", OnGotoPreviousPositionMarker)
    DrFrame.AddPluginShortcutFunction("PositionMarker", "Clear All Position Markers", OnClearAllPositionMarkers)
    DrFrame.AddPluginShortcutFunction("PositionMarker", "Show All Position Markers", OnShowAllPositionMarkers)
    DrFrame.AddPluginShortcutFunction("PositionMarker", "Get Next Global Position Markers", OnGetNextGlobalPositionMarkers)
    DrFrame.AddPluginShortcutFunction("PositionMarker", "Get Previous Global Position Markers", OnGetPreviousGlobalPositionMarkers)

    DrFrame.AddPluginPopUpMenuFunction("PositionMarker", "Toggle Position Marker", OnTogglePositionMarker)
    DrFrame.AddPluginPopUpMenuFunction("PositionMarker", "Goto Next Position Marker", OnGotoNextPositionMarker)
    DrFrame.AddPluginPopUpMenuFunction("PositionMarker", "Goto Previous Position Marker", OnGotoPreviousPositionMarker)
    DrFrame.AddPluginPopUpMenuFunction("PositionMarker", "Clear All Position Markers", OnClearAllPositionMarkers)
    DrFrame.AddPluginPopUpMenuFunction("PositionMarker", "Show All Position Markers", OnShowAllPositionMarkers)
    DrFrame.AddPluginPopUpMenuFunction("PositionMarker", "Get Next Global Position Markers", OnGetNextGlobalPositionMarkers)
    DrFrame.AddPluginPopUpMenuFunction("PositionMarker", "Get Previous Global Position Markers", OnGetPreviousGlobalPositionMarkers)

    DrFrame.LoadPluginShortcuts('PositionMarker')

    positionmarkermenu = wx.Menu()
    positionmarkermenu.Append(ID_SETPOSITIONMARKER, DrFrame.GetPluginMenuLabel('PositionMarker', 'Toggle Position Marker', 'Toggle Position Marker'))
    positionmarkermenu.Append(ID_GOTONEXTPOSITIONMARKER, DrFrame.GetPluginMenuLabel('PositionMarker', 'Goto Next Position Marker', 'Goto Next Position Marker'))
    positionmarkermenu.Append(ID_GOTOPREVIOUSPOSITIONMARKER, DrFrame.GetPluginMenuLabel('PositionMarker', 'Goto Previous Position Marker', 'Goto Previous Position Marker'))
    positionmarkermenu.Append(ID_CLEARALLPOSITIONMARKER, DrFrame.GetPluginMenuLabel('PositionMarker', 'Clear All Position Markers', 'Clear All Position Markers'))
    positionmarkermenu.Append(ID_SHOWALLPOSITIONMARKER, DrFrame.GetPluginMenuLabel('PositionMarker', 'Show All Position Markers', 'Show All Position Markers'))
    positionmarkermenu.Append(ID_GETNEXTGLOBALPOSITIONMARKER, DrFrame.GetPluginMenuLabel('PositionMarker', 'Get Next Global Position Markers', 'Get Next Global Position Markers'))
    positionmarkermenu.Append(ID_GETPREVIOUSGLOBALPOSITIONMARKER, DrFrame.GetPluginMenuLabel('PositionMarker', 'Get Previous Global Position Markers', 'Get Previous Global Position Markers'))

    DrFrame.viewmenu.AppendSeparator()
    DrFrame.viewmenu.AppendMenu(DrFrame.GetNewId(), "Position Marker", positionmarkermenu)

    DrFrame.PositionMarker_CurPosListPtr = 1
    DrFrame.PositionMarker_GeneratePosListPositionMarkList = list()

