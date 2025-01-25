# -*- coding: utf-8 -*-
# DrPython – highly customizable cross-platform IDE for Python.
# Copyright © 2004 limodou <limodou@users.sourceforge.net>
# SPDX-License-Identifier: GPL-2.0-or-later

#drDetectUTF_8

#Edited by Dan:
#Now takes raw encoding as arguments for Set/Get EncodedText.
#Also removed some uneeded code.

from __future__ import print_function

import wx, re

def utf8Detect(text):
    """Detect if a string is utf-8 encoding"""
    lastch = 0
    begin = 0
    BOM = True
    BOMchs = (0xEF, 0xBB, 0xBF)
    good = 0
    bad = 0
    for char in text:
        ch = ord(char)
        if begin < 3:
            BOM = (BOMchs[begin]==ch) and BOM
            begin += 1
            continue
        if (begin == 4) and BOM:
            break
        if (ch & 0xC0) == 0x80:
            if (lastch & 0xC0) == 0xC0:
                good += 1
            elif (lastch &0x80) == 0:
                bad += 1
        elif (lastch & 0xC0) == 0xC0:
            bad += 1

        lastch = ch

    #modi limodou 2004/04/16
    #if all characters are ascii, its encoding also can be ascii encoding or default encoding
    #in most cases, I think it's better that not recognizing it as utf-8 encoding
    if ((begin == 4) and BOM) or (good >= bad and good > 0):
        return True
    else:
        return False

#/drDetectUTF_8
#***************************************************************************

#Autodetect:  If the user has enabled autodetection,
#and the file has the proper special comment for encoding,
#return the encoding used (or None if nothing is found):

#: Regular expression to match a coding cookie, according to
#: `PEP 263 <http://www.python.org/dev/peps/pep-0263/>`_.
CODING_COOKIE_RE = re.compile(r'coding[:=]\s*([-\w.]+)')


def CheckForEncodingComment(text):
    """Checks the first two lines of given `text` for a coding cookie as
    defined by `PEP 263 <http://www.python.org/dev/peps/pep-0263/>`_.

    :returns: the encoding name found or `None` if there is no cookie.
    :rtype: str or `NoneType`
    """
    first_two_lines = '\n'.join(re.split(r'\r\n|\r|\n', text, 2)[:-1])
    match = CODING_COOKIE_RE.search(first_two_lines)
    if match:
        return match.group(1)
    else:
        return None


#What if python is not built with unicode support, but wxPython is?
#So, here is a safe way to test for ascii.

def CheckAscii(text):
    #Optimize this a little.
    _ord = ord
    for a in text:
        n = _ord(a)
        if (n < 0) or (n > 127):
            return False
    return True

def DecodeTextWith(text, encoding):
    #Try the encoding
    try:
        text = text.encode(encoding)
        return text
    except:

#***DRPYTHON TRACEBACK***
      if wx.GetApp().debugmodus:
          import sys, traceback
          slist = traceback.format_tb(sys.exc_info()[2])
          l = len(slist)
          x = 0
          rstring = ""
          while x < l:
            rstring = rstring + slist[x]
            x = x + 1

          errstring = str(sys.exc_info()[1])
          findstring = "in position "
          l = len (findstring)
          pos = errstring.find(findstring)
          posnumber = errstring[pos+l:errstring[pos:].find(':')+pos]
          charpos = int (posnumber)
          wx.MessageBox("pos: %d text(middle): ['%s']" % (charpos, text[charpos-10:charpos+10]), "Decode Text Error pos")
#***END DRPYTHON TRACEBACK***
      pass

    return None

def DecodeText(frame, text, encoding="<Default Encoding>"):
    if wx.USE_UNICODE:

        etext = None

        if encoding != "<Default Encoding>":
            etext = DecodeTextWith(text, encoding)
            if etext is not None:
                return etext

        defaultencoding = len(frame.prefs.defaultencoding) > 0

        if frame.prefs.autodetectencoding:
            enco = CheckForEncodingComment(text)
            if enco is not None:
                etext = DecodeTextWith(text, enco)
                if etext is not None:
                    return etext

            if utf8Detect(text):
                etext = DecodeTextWith(text, "utf-8")
                if etext is not None:
                    return etext

        if defaultencoding:
            etext = DecodeTextWith(text, frame.prefs.defaultencoding)
            if etext is None:
                frame.ShowMessage("There was an error using the encoding '%s'." % frame.prefs.defaultencoding, "Decoding Error")
            else:
                return etext

        if CheckAscii(text):
            return text

        if etext is None:
            etext = DecodeTextWith(text, wx.GetDefaultPyEncoding())
            if etext is None:
                raise Exception, "Encoding Error!"
            else:
                return etext

    else:
        return text

def EncodeTextWith(text, encoding):
    #Try the encoding
    try:
        #AB, 25.02.2007:
        import types
        if type(text) == types.UnicodeType:
            return text
        text = unicode(text, encoding)
        return text
    except:
        print("ERROR EncodeTextWith ", text, type(text))
        return None


def EncodeText(frame, text, encoding="<Default Encoding>", returnEncoding=False):

    if wx.USE_UNICODE:

        etext = None

        if encoding != "<Default Encoding>":
            etext = EncodeTextWith(text, encoding)
            if etext is not None:
                if returnEncoding:
                    return etext, encoding
                else:
                    return etext

        defaultencoding = len(frame.prefs.defaultencoding) > 0

        if frame.prefs.autodetectencoding:
            enco = CheckForEncodingComment(text)
            if enco is not None:
                etext = EncodeTextWith(text, enco)
                if etext is not None:
                    if returnEncoding:
                        return etext, enco
                    else:
                        return etext

            if utf8Detect(text):
                etext = EncodeTextWith(text, "utf-8")
                if etext is not None:
                    if returnEncoding:
                        return etext, "utf-8"
                    else:
                        return etext

        if defaultencoding:
            etext = EncodeTextWith(text, frame.prefs.defaultencoding)
            if etext is None:
                frame.ShowMessage("There was an error using the encoding '%s'." % frame.prefs.defaultencoding, "Encoding Error")
            else:
                if returnEncoding:
                    return etext, frame.prefs.defaultencoding
                else:
                    return etext

        if CheckAscii(text):
            if returnEncoding:
                return text, "ascii"
            else:
                return text


        if etext is None:
            etext = EncodeTextWith(text, wx.GetDefaultPyEncoding())
            if etext is None:
                # Patch by knuger, Jan 2007: added "Please try..." to error message
                raise Exception, \
                "Encoding Error! Please try another Default Encoding  (See Options  -> Preferences -> General)"
            else:
                if returnEncoding:
                    return text, wx.GetDefaultPyEncoding()
                else:
                    return text

    else:
        if returnEncoding:
            return text, "<Default Encoding>"
        else:
            return text