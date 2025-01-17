# -*- coding: utf-8 -*-
# DrPython – highly customizable cross-platform IDE for Python.
# Copyright © 2007 Antonio Barbosa <antonio.a.barbosa@gmail.com>
# SPDX-License-Identifier: GPL-2.0-or-later

#Plugin
#DrTrace

import wx
import drScrolledMessageDialog
import wx.lib.newevent
import thread
import socket

(myTraceEvent, TRACE_EVENT) = wx.lib.newevent.NewEvent()


def OnAbout(DrFrame):
  Version = "0.0.1"
  NameAndVersion = "DrTrace: " + Version + "\n"
  AboutString = NameAndVersion + "By Antonio Barbosa\nSee Readme.txt"
  drScrolledMessageDialog.ShowMessage(DrFrame, AboutString, "About")

def OnHelp(DrFrame):
  HelpString = "Traces Lines...\n"
  HelpString += "Uses sockets (port 12345)\n"
  HelpString += "\nSee Readme.txt"
  drScrolledMessageDialog.ShowMessage(DrFrame, HelpString, "Help")

def OnPreferences(DrFrame):
  DrFrame.ShowMessage("Nothing to configure ... ;)", "PREFS")


class ListenThread:
    def __init__(self, parent):
        self.parent = parent
        self.clientsocket = None
        self.keepGoing = True
        thread.start_new_thread(self.Run, ())

    def Stop(self):
        self.keepGoing = False
        if self.clientsocket:
            self.clientsocket.close()
        self.ListenSocket.close()


    def Run(self):
        self.ListenSocket = socket.socket ( socket.AF_INET, socket.SOCK_STREAM )
        self.ListenSocket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.ListenSocket.bind ( ( '', 12345 ) )
        self.ListenSocket.listen ( 1)
        while True:
            (self.clientsocket, address) = self.ListenSocket.accept()
            mess = self.clientsocket.recv ( 1024 )
            evt = myTraceEvent(value = mess)
            wx.PostEvent(self.parent, evt)


def Plugin(DrFrame):

    def OnExit(event):
        DrFrame.ListenTread.Stop()
        event.Skip()

    def OnTrace( event):
        s = event.value.split('|')
        filename = s[0]
        linenumber = int(s[1])-1
        DrFrame.OpenOrSwitchToFile(filename)

        top = linenumber - DrFrame.txtDocument.LinesOnScreen()/2
        if top < 0:
            top = 0
        DrFrame.txtDocument.ScrollToLine(top)
        DrFrame.txtDocument.GotoLine(linenumber)
        DrFrame.txtDocument.EnsureCaretVisible()
        DrFrame.txtDocument.SetFocus()

    DrFrame.Bind(wx.EVT_CLOSE, OnExit)
    DrFrame.Bind(TRACE_EVENT, OnTrace)
    DrFrame.ListenTread = ListenThread(DrFrame)
