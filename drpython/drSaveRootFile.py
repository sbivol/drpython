# -*- coding: utf-8 -*-
# DrPython – highly customizable cross-platform IDE for Python.
# Copyright © 2003-2010 Daniel Pozmanter
# SPDX-License-Identifier: GPL-2.0-or-later

# drSaveRootFile.py
# for saving files with root rights in gtk

# called from drpython.py
# with os.system("gksudo python %s %s %d" % (drSaveRootFile, self.txtDocumentArray[docPos].filename, backupfile)

import os
import sys
import wx
import shutil

#print len(sys.argv), str(sys.argv)

savefilename = sys.argv[1] #filename with root rights
tmpfilename = sys.argv[2] #savetmpfile.tmp
makebackupfile = sys.argv[3]

#print makebackupfile, type(makebackupfile), len(makebackupfile)
if makebackupfile == "1":
    try:
        shutil.copyfile(savefilename, savefilename+".bak")
        #app = wx.App()
        #wx.MessageBox("Backing up to: '" + savefilename + ".bak'", "DrPython Save Backup File Root")
    except:
        app = wx.App()
        wx.MessageBox("Error Backing up to: '" + savefilename + ".bak'", "DrPython Save Backup File Root Error")


#open the tmpfilename
tmpfile = open(tmpfilename, 'rb')
text = tmpfile.read()
tmpfile.close()

#save to filename
savefile = open(savefilename, 'wb')
savefile.write(text)
savefile.close()

#delete tmpfile, when successful
#print tmpfilename
os.remove(tmpfilename)
