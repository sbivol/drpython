# -*- coding: utf-8 -*-
# Copyright © 2007 Daniel Pozmanter
# SPDX-License-Identifier: GPL-2.0-or-later

#drscript
#This currently only works on linux (if you have xterm installed).
#You will need to modify it otherwise.

import os, sys

if 'linux' in sys.platform:
    pathtoterminal = "/usr/bin/xterm"
    termarg = "-e"
    arguments = getattr(DrScript, 'RunInTerminalArgs', '')
    command = sys.executable + ' ' + DrFrame.GetFileName() + ' ' + arguments
    os.spawnl(os.P_NOWAIT, pathtoterminal, pathtoterminal, termarg, command)
else:
    wx.MessageBox("Only supported under Linux", "RunInTerminal", wx.OK, DrFrame)
