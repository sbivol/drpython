# -*- coding: utf-8 -*-
# DrPython – highly customizable cross-platform IDE for Python.
# Copyright © 2003-2010 Daniel Pozmanter
# SPDX-License-Identifier: GPL-2.0-or-later

#Open Imported Module Dialog

import os, sys, keyword
import wx
from drSingleChoiceDialog import drSingleChoiceDialog

#*******************************************************************************************************
#Utility Functions for parsing import strings,
#and getting the path for each module.

def GetModulePath(filepath, selmodule, platformiswin):
    moduletext = selmodule
    #Special Cases:
    if selmodule == "os.path":
        if platformiswin:
            selmodule = "ntpath"
        elif os.name == "mac":
            selmodule = "macpath"
        else:
            selmodule = "posixpath"

    selectedmodule = selmodule.replace('.', '') + ".py"
    #Handle cases like 'import wx' == import 'wx.__init__'
    selectedinitmodule = selmodule.replace('.', '/') + "/__init__.py"

    fselectedmodule = os.path.join(filepath, selectedmodule)
    if os.path.exists(fselectedmodule):
        return moduletext, (fselectedmodule)
    fselectedinitmodule = os.path.join(filepath, selectedinitmodule)
    if os.path.exists(fselectedinitmodule):
        return moduletext, (fselectedinitmodule)

    #Search for the file:
    for somepath in sys.path:
        modulefile = os.path.join(somepath.replace('\\', '/'), selectedmodule)
        initfile = os.path.join(somepath.replace('\\', '/'), selectedinitmodule)
        if os.path.exists(modulefile):
            return moduletext, modulefile
        elif os.path.exists(initfile):
            return moduletext, initfile

    return moduletext, None

def ParseImportStatement(matches):
    targetarray = map(lambda x: x.strip().split(), matches)
    results = []
    for item in targetarray:
        x = 0
        isfrom = (item[0] == "from")
        l = len(item)
        while x < l:
            if item[x].find(',') > -1:
                y = item.pop(x)
                ya = y.split(',')
                ly = len(ya)
                counter = 0
                while counter < ly:
                    if not ya[counter]:
                        ya.pop(counter)
                        ly -= 1
                    else:
                        counter += 1
                item.extend(ya)
                l = l + len(ya) - 1
            elif item[x] == "as":
                item.pop(x)
                try:
                    item.pop(x)
                    l -= 2
                except:
                    l -= 1
            elif item[x] == '*':
                item.pop(x)
                l -= 1
            elif item[x] in keyword.kwlist:
                item.pop(x)
                l -= 1
            else:
                if (x > 0) and isfrom:
                    a = item.pop(x)
                    item.insert(x, item[0] + '.' + a)
                x += 1
        results.append(item)
    return results


#*******************************************************************************************************

class drOpenImportedModuleDialog(drSingleChoiceDialog):
    def __init__(self, parent, modulelist, point=wx.DefaultPosition, size=(250, 300)):
        drSingleChoiceDialog.__init__(self, parent, "Open Imported Module", modulelist, point, size)

        #Why is this needed?  Who knows.  But it is.
        self.Move(point)

        self.Bind(wx.EVT_CLOSE, self.OnCloseW)

        self.parent.LoadDialogSizeAndPosition(self, "openimportedmoduledialog.sizeandposition.dat")
        if parent.PLATFORM_IS_GTK: #does not get initially the focus (bug tracker #1903778, "Open Imported Module: focus problem", 29.02.2008: from Jon White, thanks.
            self.SetFocus()

    def GetSelectedModule(self):
        return self.GetStringSelection()

    def OnbtnCancel(self, event):
        self.OnCloseW(None)
        drSingleChoiceDialog.OnbtnCancel(self, event)

    def OnbtnOk(self, event):
        self.OnCloseW(None)
        drSingleChoiceDialog.OnbtnOk(self, event)

    def OnCloseW(self, event):
        self.parent.SaveDialogSizeAndPosition(self, "openimportedmoduledialog.sizeandposition.dat")
        if event is not None:
            event.Skip()
