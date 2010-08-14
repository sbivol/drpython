#   Programmer: Daniel Pozmanter
#   E-mail:     drpython@bluebottle.com

#   Copyright 2004-2005

#   Programmer: Tom De Muer
#   E-mail:     tomdemuer@users.sourceforge.net
#
#   Copyright 2004 Tom De Muer
#
#   Distributed under the terms of the GPL (GNU Public License)
#
#   The DrPython License:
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
#
# Credits :
#    This code is based on the original AutoComplete code from
#    Daniel Pozmanter released under the GPL.  You can find the original
#    AutoComplete code on the project site of DrPython.
#    Thanks to Daniel Pozmanter and Franz Steinhaeusler for their support.
#
# Changelog:
#    15/7/04 :   0.0.0  first public release
#                0.0.0a expanded choice for different keyboards
#    16/7/04 :   0.0.0b Reorganized the event binding of the plugin.
#                       Now the plugin binds to shortcuts.
#                       Thx to Daniel Pozmanter for the suggestions!
#    17/7/04 :   0.0.0c If no documentation is found the signature is shown
#    18/7/04 :   0.0.1  Local import aliases are recognized
#                       Local functions are recognized
#                       Fixed bug where ident[len(... doesn't get recognized as
#                       trigger for 'len', now searching for identifiers instead of
#                       non-whitespace
#    19/7/04 :   0.0.1a Local imports without alias are recognized
#    20/7/04 :   0.0.2  Bug fix in function signature rendering
#    21/7/04 :   0.0.2a Global variables eliminated to avoid pollution of namespace
#                       Added some documentation, no functional changes

#**************************************************

#As of 0.0.3, By Daniel Pozmanter.
#Versions 0.0.0 - 0.0.2 by Tom (Original CallTips Code by Tom) (Original Autocomplete Code by Dan).

#0.0.3 Changelog:
#Bug Report, Thanks Klaus O.
#Bugfix, thanks Franz Steinhausler
#I cleaned up help and about a bit.
#Plus you can now update th namespace from the pop up menu
#or the toolbar.

#0.1.0:  Now works in the Active Styled Text Control (DrFrame.GetActiveSTC).
#Bug-Report/Feature Request, Thanks Rene Aguirre
#Updated with 3.9.x changes.
#Now uses manually set shortcuts for autocomplete and calltips,
#to make things simpler.
#Updated the documentation.

#0.2.0:
#Removed parsing code, now uses faster re method.
#Optional toggle codecompletion shortcut added.
#Removed manual update namespace, it is now automatic.
#Indentation Type is now tabs.
#Cleaned Up Imports, Documentation.
#Only does autocomplete for python files (bug-report, thanks Franz Steinhausler).

#0.2.1:
#Now shows the shortcut in the menu.
#Bug-Report with Fix from Franz
#Minor help typo fixed.

#0.2.2:
# update for wxPython 2.8 and DrPython 1.65.


#0.2.3:
# 26 Nov 2007 update by Antonio Barbosa:
# hack to survive with accented chars (unicode nightmare!)
# key combination Ctrl+Space to restore autocompletion
# AutoCompSetIgnoreCase=True

#0.3.0:
# 12 Aug 2010 update by Franz Steinhaeusler:
#Version: 0.3.0 (Franz Steinhaeusler)
#complete rewrite: large parts of code are taken from Cody Precord's Editra
#thanks
#Experimental AutoCompManager (shows a listbox, which is sortable)
#it is a long plugin, but I want to keep it in one single file, as all other plugins
#anyway it is the only longer plugin

#**************************************************

#The version 0.0.3 mentioned below was not released.
#(or if it was, it was integrated into 0.0.2).
#version 0.0.3 is 0.0.2 modified by Dan
#using the bugfix given by Franz in the forums.

#    06/8/04 :   0.0.3  Complete rewrite, functionality now also include AutoComplete
#                       The python parser module is used to extract information
#    10/8/04 :   0.0.3a Added shortcut for manual update of parse info
#                       Preferences
#    18/8/04 :   0.0.3b Fixed preferences bug
#                       Fixed bug in calltips on variables
#    26/8/04 :   0.0.3c Support for hiding the "__" methods
#    26/8/04 :   0.0.0  Renamed to CodeCompletion
#    06/9/04 :   0.0.1  Only active when document is identified as Python (thx Franz Steinhaeusler)
#                       Turned of the debug log by default
#    25/9/04 :   0.0.2  Possible to bind to other keys than "." and "(" by ignoring them (thx Dan Kruger)
#                       CodeCompletion now sees more functions (thx Dan Kruger)
#
#    This plugin for DrPython can show calltips and autocompletion info


import wx
import sys
import re
import os.path
import inspect
import tokenize
import types
from token import NAME, DEDENT, STRING
from StringIO import StringIO
from wx.py import introspect
import drPrefsFile
import wx.lib.mixins.listctrl  as  listmix
import cStringIO

#global variable
result_autocompmanager = None

#==========================
#begin Code from Cody Precords Editra
#==========================


###############################################################################
# Name: completer.py                                                          #
# Purpose: Autcompleter interface base class.                                 #
# Author: Cody Precord <cprecord@editra.org>                                  #
# Copyright: (c) 2009 Cody Precord <staff@editra.org>                         #
# License: wxWindows License                                                  #
###############################################################################

"""
Base class for autocompletion providers to implement the completion interface.

@summary: Autocompleter base class

"""

__author__ = "Cody Precord <cprecord@editra.org>"
__svnid__ = "$Id: completer.py 63531 2010-02-21 15:48:53Z CJP $"
__revision__ = "$Revision: 63531 $"

__all__ = [ 'TYPE_FUNCTION', 'TYPE_METHOD', 'TYPE_CLASS', 'TYPE_ATTRIBUTE',
            'TYPE_VARIABLE', 'TYPE_ELEMENT', 'TYPE_PROPERTY', 'TYPE_UNKNOWN',
            'BaseCompleter', 'Symbol', 'CreateSymbols' ]


# Image Type Ids
TYPE_FUNCTION, \
TYPE_METHOD, \
TYPE_CLASS, \
TYPE_ATTRIBUTE, \
TYPE_PROPERTY, \
TYPE_VARIABLE, \
TYPE_ELEMENT, \
TYPE_UNKNOWN = range(1, 9)


class Symbol(object):
    """ Defines a symbol as parsed by the autocompleter.
    Symbols with the same name and different type are EQUAL
    Symbol hash is based on symbol NAME

    """
    def __init__(self, name, type):
        """ Constructor
        @param Name: Symbol name
        @param Type: Symbol type, one of the TYPE_FUNCTION ... TYPE_UNKNOWN range

        """
        object.__init__(self)

        # Attributes
        self.__name = unicode(name)
        self.__type = type

    def __eq__(self, other):
        return (self.__name == other.__name)

    def __lt__(self, other):
        return (self.__name < other.__name)

    def __le__(self, other):
        return (self.__name <= other.__name)

    def __ne__(self, other):
        return (self.__name != other.__name)

    def __gt__(self, other):
        return (self.__name > other.__name)

    def __ge__(self, other):
        return (self.__name >= other.__name)

    # TODO: this task should probably be delegated to the ui
    def __str__(self):
        if self.__type != TYPE_UNKNOWN:
            return u'?'.join([self.__name, unicode(self.__type)])
        else:
            return self.Name

    def __hash__(self):
        return self.__name.__hash__()

    @property
    def Name(self):
        return self.__name

    @property
    def Type(self):
        return self.__type

def CreateSymbols(arglst, symtype=TYPE_UNKNOWN):
    """Convert a list of strings to a list of Symbol objects
    @param arglst: list of strings
    @keyword symtype: TYPE_FOO
    @return: list of Symbols

    """
    return [ Symbol(obj, symtype) for obj in arglst ]

class BaseCompleter(object):
    """Base Autocomp provider class"""
    def __init__(self, parent):
        """Initializes the autocompletion service
        @param parent: parent of this service object

        """
        object.__init__(self)

        # Attributes
        self._buffer = parent
        self._log = wx.GetApp().GetLog()
        self._case_sensitive = False
        self._autocomp_after = False
        self._choose_single = True

        self._autocomp_keys = list()
        self._autocomp_stop = u''
        self._autocomp_fillup = u''
        self._calltip_keys = list()
        self._calltip_cancel = list()

    def GetAutoCompList(self, command):
        """Retrieves the sorted autocomplete list for a command
        @param command: command string to do lookup on
        @return: list of strings

        """
        return list()

    def GetCallTip(self, command):
        """Returns the calltip string for a command
        @param command: command to get callip for (string)
        @return: string

        """
        return u''

    def OnCompletionInserted(self, pos, text):
        """Called by the buffer when an autocomp selection has been inserted.
        The completer can override this method to
        @param pos: Position the caret was at before the insertion
        @param text: text that was inserted at pos

        """
        pass

    def GetAutoCompKeys(self):
        """Returns the list of key codes for activating the autocompletion.
        @return: list of characters used for activating autocompletion

        """
        return self._autocomp_keys

    def IsCallTipEvent(self, evt):
        """Should a calltip be shown for the given key combo"""
        if evt.ControlDown() and evt.GetKeyCode() == ord('9'):
            return True
        return False

    def IsAutoCompEvent(self, evt):
        """Is it a key combination that should allow completions to be shown
        @param evt: wx.KeyEvent
        @return: bool
        @todo: this shoud probably be handled in edstc

        """
        if evt.ControlDown() and evt.GetKeyCode() == wx.WXK_SPACE:
            return True
        return False

    def SetAutoCompKeys(self, key_list):
        """Set the keys to provide completions on
        @param key_list: List of key codes

        """
        self._autocomp_keys = key_list

    def GetAutoCompStops(self):
        """Returns a string of characters that should cancel
        the autocompletion lookup.
        @return: string of characters that will hide the autocomp/calltip

        """
        return self._autocomp_stop

    def SetAutoCompStops(self, stops):
        """Set the keys to cancel autocompletions on.
        @param stops: string

        """
        self._autocomp_stop = stops

    def GetAutoCompFillups(self):
        """Get the list of characters to do a fillup on
        @return: string

        """
        return self._autocomp_fillup

    def SetAutoCompFillups(self, fillups):
        """Set the list of characters to do a fillup on
        @param fillups: string

        """
        self._autocomp_fillup = fillups

    def GetCallTipKeys(self):
        """Returns the list of keys to activate a calltip on
        @return: list of calltip activation keys

        """
        return self._calltip_keys

    def SetCallTipKeys(self, keys):
        """Set the list of keys to activate calltips on
        @return: list of calltip activation keys

        """
        self._calltip_keys = keys

    def GetCallTipCancel(self):
        """Get the list of key codes that should stop a calltip"""
        return self._calltip_cancel

    def SetCallTipCancel(self, key_list):
        """Set the list of key codes that should stop a calltip"""
        self._calltip_cancel = key_list

    def GetBuffer(self):
        """Get the reference to the buffer this autocomp object is owned by
        @return: EditraStc

        """
        return self._buffer

    def GetCaseSensitive(self):
        """Are commands case sensitive or not
        @return: bool

        """
        return self._case_sensitive

    def SetCaseSensitive(self, sensitive):
        """Set whether this completer is case sensitive or not
        @param sensitive: bool

        """
        self._case_sensitive = sensitive

    def GetChooseSingle(self):
        """Get whether the completer should automatically choose a selection
        when there is only one symbol in the completion list.
        @return: bool

        """
        return self._choose_single

    def SetChooseSingle(self, single):
        """Set whether the completer should automatically choose a selection
        when there is only one symbol in the completion list.
        @param single: bool

        """
        self._choose_single = single

    def ShouldCheck(self, cpos):
        """Should completions be attempted
        @param cpos: current buffer position
        @return: bool

        """
        buff = self.GetBuffer()
        rval = True
        if buff is not None:
            if buff.IsString(cpos) or buff.IsComment(cpos):
                rval = False

        return rval

# Utility Functions
def _cleanstr(doc):
    """Clean up a docstring by removing quotes
    @param doc: docstring to clean up

    """
    return doc.replace('"', ' ').replace("'", ' ')

def _sanitize(cstr):
    """Sanitize a command string for namespace lookup
    @param cstr: command string to cleanup

    """
    val = ''
    level = 0
    for char in cstr:
        if char in ('(', '{', '['):
            level += 1
        elif char in (']', '}', ')'):
            level -= 1
        elif level == 0:
            val += char
    return val

# Main Parser

class PyParser:
    """Python parsing class"""
    def __init__(self):
        """Initialize and create the PyParser"""
        # Attributes
        self.top = Scope('global', 0)
        self.scope = self.top
        self.gen = None  # Token Generator
        self.curline = 0 # Current parse line
        self.currentscope = None # Current scope in parse

    def _parsedotname(self, pre=None):
        """Parse a dotted name string
        @return: tuple of (dottedname, nexttoken)

        """
        name = []
        if pre == None:
            tokentype, token = self.next()[:2]
            if tokentype != NAME and token != '*':
                return ('', token)
        else:
            token = pre

        name.append(token)
        while True:
            tokentype, token = self.next()[:2]
            if token != '.':
                break

            tokentype, token = self.next()[:2]
            if tokentype != NAME:
                break
            name.append(token)
        return (".".join(name), token)

    def _parseimportlist(self):
        """Parse and collect import statements
        @return: list of imports

        """
        imports = []
        while True:
            name, token = self._parsedotname()
            if not name:
                break

            name2 = ''
            if token == 'as':
                name2, token = self._parsedotname()

            imports.append((name, name2))
            while token != "," and "\n" not in token:
                token = self.next()[1]

            if token != ",":
                break

        return imports

    def _parenparse(self):
        """Parse paren enclosed statement
        @return: list of named items enclosed in the parens

        """
        name = ''
        names = []
        level = 1
        while True:
            token = self.next()[1]
            if token in (')', ',') and level == 1:
                names.append(name)
                name = ''
            if token == '(':
                level += 1
            elif token == ')':
                level -= 1
                if level == 0:
                    break
            elif token == ',' and level == 1:
                pass
            else:
                name += str(token)

        return names

    def _parsefunction(self, indent):
        """Parse a function definition at the given scope of
        indentation and create a class token object from the
        results.
        @param indent: scope of functions declaration

        """
        self.scope = self.scope.pop(indent)
        tokentype, fname, indent = self.next()
        if tokentype != NAME:
            return None

        tokentype, open_paren, indent = self.next()
        if open_paren != '(':
            return None

        params = self._parenparse()
        tokentype, colon, indent = self.next()
        if colon != ':':
            return None

        return Function(fname, params, indent)

    def _parseclass(self, indent):
        """Parse a class definition at the given scope of
        indentation and create a class token object from the
        results.
        @param indent: scope of classes declaration

        """
        self.scope = self.scope.pop(indent)
        tokentype, cname = self.next()[:-1]
        if tokentype != NAME:
            return None

        super_cls = []
        tokentype, next = self.next()[:-1]
        if next == '(':
            super_cls = self._parenparse()
        elif next != ':':
            return None

        return Class(cname, super_cls, indent)

    # TODO this returns invalid tokens for some assignment statements.
    #      In order to avoid this from breaking the eval the statements
    #      are currently compiled to check syntax and filter accordingly.
    #      Need to find why the parse is failing on valid code sometimes.
    def _parseassignment(self):
        """Parse a variable assignment to resolve the variables type
        for introspection.
        @return: string of objects type

        """
        assign = ''
        tokentype, token = self.next()[:-1]
        tokens = {
                   # Dict
                   '{' : '{}', 'dict' : '{}',
                   'locals' : '{}', 'globals' : '{}',
                   # File
                   'open' : 'file', 'file' : 'file',
                   # List
                   '[' : '[]', 'list' : '[]',
                   'dir' : '["",""]', 'zip' : '[]', 'map' : '[]',
                   'sorted' : '[]', 'range' : '[]',
                   # NoneType
                   'None' : '_PyCmplNoType()',
                   # Number
                   tokenize.NUMBER : '0', 'ord' : '0', 'id' : '0',
                   'abs' : '0', 'sum' : '0', 'pow' : '0', 'len' : '0',
                   'hash' : '0',
                   # String
                   tokenize.STRING : '""', 'str' : '""',
                   'repr' : '""', 'chr' : '""', 'unichr' : '""',
                   'hex' : '""', 'oct' : '""',
                   # Type
                   'type' : 'type(_PyCmplNoType)',
                   # Tuple
                   '(' : '()', 'tuple' : '()', 'coerce' : '()'
                 }

        if tokentype == tokenize.NUMBER or tokentype == tokenize.STRING:
            return token #token = tokentype

        if token in tokens:
            return tokens[token]
        else:
            # NOTE: This part of the parse is where the problem is happening
            assign += token
            level = 0
#            tstack = list()
            while True:
                tokentype, token = self.next()[:-1]
#                tstack.append((assign, token, level))
                if token in ('(', '{', '['):
                    level = level + 1
                elif token in (']', '}', ')'):
                    level = level - 1
                    if level == 0 or level == -1:
                        break
                elif level == 0:
                    # end of line
                    if token in (';', '\n'):
                        break
                    elif token == ',':
                        assign = ''
                    else:
                        assign += token

        # Check syntax to filter out bad tokens
        # NOTE: temporary till parser is improved more
        try:
            compile(assign, '_pycomp', 'eval')
        except:
#            print ""
#            for t in tstack:
#                print t
#            print assign
#            print ""
#            print ""
            dbg("[pycomp][err] parseassignment bad token: %s" % assign)
            return None
        else:
            return assign

    def next(self):
        """Get tokens of next line in parse
        @return: tuple of (type, token, indent)

        """
        ttype, token, (lineno, indent) = self.gen.next()[:3]
        if lineno == self.curline:
            self.currentscope = self.scope
        return (ttype, token, indent)

    def _adjustvisibility(self):
        """Adjust the visibility of the current contexts scope
        @return: current scope

        """
        newscope = Scope('result', 0)
        scp = self.currentscope
        while scp != None:
            if type(scp) == Function:
                cut = 0

                #Handle 'self' params
                if scp.parent != None and type(scp.parent) == Class:
                    cut = 1
                    params = scp.params[0]
                    ind = params.find('=')
                    if ind != -1:
                        params = params[:ind]
                    newscope.local('%s = %s' % (scp.params[0], scp.parent.name))

                for param in scp.params[cut:]:
                    ind = param.find('=')
                    if len(param) == 0:
                        continue

                    if ind == -1:
                        newscope.local('%s = _PyCmplNoType()' % param)
                    else:
                        newscope.local('%s = %s' % (param[:ind],
                                                    _sanitize(param[ind+1:])))

            for sub in scp.subscopes:
                newscope.add(sub.copy_decl(0))

            for loc in scp.locals:
                newscope.local(loc)

            scp = scp.parent

        self.currentscope = newscope
        return self.currentscope

    def parse(self, text, curline=0):
        """Parse the given text
        @param text: python code text to parse
        @keyword curline: current line of cursor for context

        """
        self.curline = curline
        buf = StringIO(text)
        self.gen = tokenize.generate_tokens(buf.readline)
        self.currentscope = self.scope

        try:
            freshscope = True
            while True:
                tokentype, token, indent = self.next()

                if tokentype == DEDENT or token == "pass":
                    self.scope = self.scope.pop(indent)
                elif token == 'def':
                    func = self._parsefunction(indent)
                    if func == None:
                        #print "function: syntax error..."
                        continue
                    freshscope = True
                    self.scope = self.scope.add(func)
                elif token == 'class':
                    cls = self._parseclass(indent)
                    if cls == None:
                        #print "class: syntax error..."
                        continue
                    freshscope = True
                    self.scope = self.scope.add(cls)

                elif token == 'import':
                    imports = self._parseimportlist()
                    for mod, alias in imports:
                        loc = "import %s" % mod
                        if len(alias) > 0:
                            loc += " as %s" % alias
                        self.scope.local(loc)
                    freshscope = False
                elif token == 'from':
                    mod, token = self._parsedotname()
                    if not mod or token != "import":
                        #print "from: syntax error..."
                        continue
                    names = self._parseimportlist()
                    for name, alias in names:
                        loc = "from %s import %s" % (mod, name)
                        if len(alias) > 0:
                            loc += " as %s" % alias
                        self.scope.local(loc)
                    freshscope = False

                elif tokentype == STRING:
                    if freshscope:
                        self.scope.doc(token)
                elif tokentype == NAME:
                    name, token = self._parsedotname(token)
                    if token == '=':
                        stmt = self._parseassignment()
                        dbg("[pycomp] parseassignment: %s = %s" % (name, stmt))
                        if stmt != None:
                            # XXX Safety Check don't allow assigments to
                            # item attributes unless the attribute is self
                            if u'.' not in name or name.startswith(u'self'):
                                self.scope.local("%s = %s" % (name, stmt))
                    freshscope = False
        except StopIteration: #thrown on EOF
            pass
        except:
            dbg("[pycomp][err] Pyparser.parse: %s, %s" %
                (sys.exc_info()[0], sys.exc_info()[1]))
        return self._adjustvisibility()

# Code objects

class Scope(object):
    """Base class for representing code objects"""
    def __init__(self, name, indent):
        """Initialize the scope
        @param name: name of this object
        @param indent: the indentation/level of this scope

        """
        self.subscopes = []
        self.docstr = ''
        self.locals = []
        self.parent = None
        self.name = name
        self.indent = indent

    def add(self, sub):
        """Push a subscope into this scope
        @param sub: sub scope to push

        """
        sub.parent = self
        self.subscopes.append(sub)
        return sub

    def doc(self, docstr):
        """Format and set the doc string for this scope
        @param docstr: Docstring to format and set

        """
        dstr = docstr.replace('\n', ' ')
        dstr = dstr.replace('\t', ' ')
        dstr = dstr.replace('  ', ' ')

        if len(dstr):
            while len(dstr) and dstr[0] in '"\' ':
                dstr = dstr[1:]

            while len(dstr) and dstr[-1] in '"\' ':
                dstr = dstr[:-1]

        self.docstr = dstr

    def local(self, loc):
        """Add an object to the scopes locals
        @param loc: local object to add to locals

        """
        self._checkexisting(loc)
        self.locals.append(loc)

    def copy_decl(self, indent=0):
        """Copy a scope's declaration only, at the specified indent level
        - not local variables
        @keyword indent: indent level of scope declaration

        """
        return Scope(self.name, indent)

    def _checkexisting(self, test):
        """Convienance function... keep out duplicates
        @param test: assignment statement to check for existance of
                     variable in the scopes locals

        """
        if test.find('=') > -1:
            var = test.split('=')[0].strip()
            for loc in self.locals:
                if loc.find('=') > -1 and var == loc.split('=')[0].strip():
                    self.locals.remove(loc)

    def get_code(self):
        """Get a string of code that represents this scope
        @return: string

        """
        cstr = '"""' + self.docstr + '"""\n'
        for loc in self.locals:
            if loc.startswith('import') or loc.startswith('from'):
                cstr += loc + '\n'

        # we need to start with this, to fix up broken completions
        # hopefully this name is unique enough...
        cstr += 'class _PyCmplNoType:\n    def __getattr__(self,name):\n        return None\n'

        for sub in self.subscopes:
            cstr += sub.get_code()

        for loc in self.locals:
            if not loc.startswith('import'):
                cstr += loc + '\n'

        return cstr

    def pop(self, indent):
        """Pop the scope until it is at the level of the given
        indent.
        @param indent: indent level to pop scope to
        @return: scope of given indent level

        """
        outer = self
        while outer.parent != None and outer.indent >= indent:
            outer = outer.parent
        return outer

    def currentindent(self):
        """Return string of current scopes indent level
        @return: string of spaces

        """
        return '    ' * self.indent

    def childindent(self):
        """Return string the next scopes indentation level
        @return: string of spaces

        """
        return '    ' * (self.indent + 1)

class Class(Scope):
    """Class for representing a python class object for the parser"""
    def __init__(self, name, supers, indent):
        """initialize the class object
        @param name: name of class
        @param supers: classes super classes
        @param indent: scope of indentation

        """
        Scope.__init__(self, name, indent)
        self.supers = supers

    def copy_decl(self, indent=0):
        """Create a copy of the class object with a scope at the
        given level of indentation.
        @keyword indent: scope of indentation

        """
        cls = Class(self.name, self.supers, indent)
        for scope in self.subscopes:
            cls.add(scope.copy_decl(indent + 1))
        return cls

    def get_code(self):
        """Get the code string representation of the Class object
        @return: string

        """
        cstr = '%sclass %s' % (self.currentindent(), self.name)
        if len(self.supers) > 0:
            cstr += '(%s)' % ','.join(self.supers)

        cstr += ':\n'
        if len(self.docstr) > 0:
            cstr += self.childindent() + '"""' + self.docstr + '"""\n'
        if len(self.subscopes) > 0:
            for sub in self.subscopes:
                cstr += sub.get_code()
        else:
            cstr += '%spass\n' % self.childindent()
        return cstr



# This code below is a modified and adapted version of the pythoncomplete
# Omni completion script for vim. The original vimscript can be found at the
# following address: http://www.vim.org/scripts/script.php?script_id=1542
def dbg(msg):
    #wx.GetApp().GetLog()(msg)
    #print msg
    pass

class PyCompleter(object):
    """Python code completion provider"""
    def __init__(self):
        self.compldict = {}
        self.parser = PyParser()

    def evalsource(self, text, line=0):
        """Evaluate source for introspection
        @param text: Text to evaluate
        @keyword line: current line of cursor

        """
        scope = self.parser.parse(text.replace('\r\n', '\n'), line)
        src = scope.get_code()
        dbg("[pycomp] Generated source: %s" % src)
        try:
            exec src in self.compldict
        except Exception, msg:
            dbg("[pycomp][err] src exec: %s" % msg)

        for loc in scope.locals:
            try:
                exec loc in self.compldict
            except Exception, msg:
                dbg("[pycomp][err] local exec %s [%s]" % (msg, loc))

    def get_arguments(self, func_obj):
        """Get the arguments of a given function obj
        @param func_obj: function object to get parameters for

        """
        def _ctor(obj):
            """Get the constructor for an object"""
            try:
                return obj.__init__.im_func
            except AttributeError:
                for base in obj.__bases__:
                    constructor = getattr(base, '__init__', None)
                    if constructor is not None:
                        return constructor
            return None

        arg_offset = 1
        if type(func_obj) == types.ClassType:
            func_obj = _ctor(func_obj)
        elif type(func_obj) == types.MethodType:
            func_obj = func_obj.im_func
        else:
            arg_offset = 0

        arg_text = ''
        if type(func_obj) in [types.FunctionType, types.LambdaType]:
            try:
                fcode = func_obj.func_code
                real_args = fcode.co_varnames[arg_offset:fcode.co_argcount]
                defaults = func_obj.func_defaults or ''
                defaults = [ "=%s" % name for name in defaults ]
                defaults = [""] * (len(real_args) - len(defaults)) + defaults
                items = [ arg + default
                          for arg, default in zip(real_args, defaults) ]
                if fcode.co_flags & 0x4:
                    items.append("...")
                if fcode.co_flags & 0x8:
                    items.append("***")
                arg_text = (','.join(items)) + ')'

            except Exception, msg:
                dbg("[pycomp][err] get_arguments: %s" % msg)

        if len(arg_text) == 0:
            # The doc string sometimes contains the function signature
            #  this works for alot of C modules that are part of the
            #  standard library
            doc = getattr(func_obj, '__doc__', False)
            if doc:
                doc = str(doc)
                doc = doc.lstrip()
                pos = doc.find('\n')
                if pos > 0:
                    sigline = doc[:pos]
                    lidx = sigline.find('(')
                    ridx = sigline.find(')')
                    if lidx > 0 and ridx > 0:
                        arg_text = sigline[lidx + 1 : ridx] + ')'

        if len(arg_text) == 0:
            arg_text = ')'

        return arg_text

    def get_completions(self, context, match='', ctip=False):
        """Get the completions for the given context
        @param context: command string to get completions for
        @keyword match: for matching an incomplete command string
        @keyword ctip: Get a calltip for the context instead of completion list
        @return: list of dictionaries

        """
        dbg("[pycomp] get_completions('%s','%s')" % (context, match))
        stmt = context + match

        try:
            result = None
            compdict = {}
            ridx = stmt.rfind('.')
            if len(stmt) > 0 and stmt[-1] == '(':
                if ctip:
                    # Use introspect for calltips for now until some
                    # issues are sorted out with the main parser

                    try:
                        sys.ps2
                    except AttributeError:
                        sys.ps2 = '...'

                    tip = introspect.getCallTip(_sanitize(stmt),
                                                self.compldict)[2]
                    if not isinstance(tip, basestring):
                        tip = u""
                    return tip
                else:
                    result = eval(_sanitize(stmt[:-1]), self.compldict)
                    #print "getcompletions: ", result, type(result)
                    doc = max(getattr(result, '__doc__', ''), ' ')
                    return [{'word' : _cleanstr(self.get_arguments(result)),
                             'info' : _cleanstr(doc)}]
            elif ridx == -1:
                match = stmt
                compdict = self.compldict
            else:
                match = stmt[ridx+1:]
                stmt = _sanitize(stmt[:ridx])
                result = eval(stmt, self.compldict)
                #print "getcompletions2: ", result, type(result), dir (result)

                #getcompletions2:  <class 'wx._windows.Dialog'> <type 'type'> ['AcceleratorTable',
                #todo dir, base class
                # da vorberiten fuer autocomp (abfragen, ob checkoder pref eingestellt ist)

                compdict = dir(result)
                #if autocompmanager
                #    return result
                #    result dann vorbereiten (dir result), class_parent

            dbg("[pycomp] completing: stmt:%s" % stmt)
            completions = []
            isdict = isinstance(compdict, dict)
            for meth in compdict:
                if meth == "_PyCmplNoType":
                    continue #this is internal

                try:
#                     dbg('[pycomp] possible completion: %s' % meth)
                    if meth.find(match) == 0:
                        if result is None:
                            # NOTE: when result is none compdict is a list
                            inst = meth #compdict[meth]
                            #print "res is none"
                        else:
                            inst = getattr(result, meth, None)
                        #print "getcompletions3: ", inst, type(inst), dir (inst), meth
                        # TODO: necessary check to handle some odd swig related
                        #       errors. Find out why type 'swigvarlink' causes
                        #       the exception Unknown C global variable.
                        if len(dir(inst)):
                            doc = getattr(inst, '__doc__', None)
                            if doc is None:
                                doc = max(getattr(result, '__doc__', ' '), ' ')
                        else:
                            doc = ' '

                        if isdict:
                            typestr = str(compdict[inst])
                        else:
                            typestr = str(inst)

                        comp = {'word' : meth,
                                'abbr' : meth,
                                'info' : _cleanstr(str(doc)),
                                'type' : typestr}

                        if "function" in typestr:
                            comp['word'] += '('
                            comp['abbr'] += '(' + _cleanstr(self.get_arguments(inst))
                            comp['type'] = "function"
                        elif "method" in typestr or "slot wrapper" in typestr:
                            comp['word'] += '('
                            comp['abbr'] += '(' + _cleanstr(self.get_arguments(inst))
                            comp['type'] = "method"
                        elif "module" in typestr:
                            comp['word'] += '.'
                            comp['type'] = "module"
                        elif "class" in typestr:
                            comp['word'] += '('
                            comp['abbr'] += '('
                            comp['type'] = "class"
                        elif "attribute" in typestr or \
                             (not typestr.startswith('__') and \
                              not typestr.startswith('<')):
                            comp['type'] = "attribute"
                        elif "property" in typestr:
                            comp['type'] = "property"
#                        else:
#                            print typestr, meth

                        completions.append(comp)
                except Exception, msg:
                    dbg("[pycomp][err] inner completion: %s [stmt='%s']:" % (msg, stmt))
            #print "results: " , result, type (result), dir (result)
            global result_autocompmanager
            result_autocompmanager = result
            #print "result_autocompmanager1: ", result_autocompmanager, dir (result_autocompmanager)
            #print "completions: ", completions,
            #print "completions tpye, dir: ", type (completions), dir (completions)
            return completions
        except Exception, msg:
            dbg("[pycomp][err] get_completions: %s [stmt='%s']" % (msg, stmt))
            if ctip:
                return u""
            return []

class Function(Scope):
    """Create a function object for representing a python function
    definition in the parser.

    """
    def __init__(self, name, params, indent):
        """Create the function object
        @param name: name of function
        @param params: the functions parameters
        @param indent: indentation level of functions declaration (scope)

        """
        Scope.__init__(self, name, indent)
        self.params = params

    def copy_decl(self, indent=0):
        """Create a copy of the functions declaration at the given
        scope of indentation.
        @keyword indent: indentation level of the declaration

        """
        return Function(self.name, self.params, indent)

    def get_code(self):
        """Get code string representation of the function object
        @return: string

        """
        cstr = "%sdef %s(%s):\n" % \
            (self.currentindent(), self.name, ','.join(self.params))
        if len(self.docstr) > 0:
            cstr += self.childindent() + '"""' + self.docstr + '"""\n'
        cstr += "%spass\n" % self.childindent()
        return cstr

def GetCommandStr(DrFrame, forcalltip=False):
    """Gets the command string to the left of the autocomp
    activation character.
    @return: the command string to the left of the autocomp char
    @todo: fillups are currently disabled. See note in Configure.

    """
    # NOTE: the column position returned by GetCurLine is not correct
    #       for multibyte characters.

    self = DrFrame.GetActiveSTC()
    #print "forcalltip", forcalltip
    line, col = self.GetCurLine()
    col = self.GetColumn(self.GetCurrentPos())

#    #=======
#    #orig code, changed a little
#    #cmd_lmt = list(self._code['compsvc'].GetAutoCompStops() + \
#    #               self._code['compsvc'].GetAutoCompFillups())
#    #for key in self._code['compsvc'].GetAutoCompKeys():
#    #    kval = unichr(key)
#    #    if kval in cmd_lmt:
#    #        cmd_lmt.remove(kval)
#
#    curr_pos = col - 1
#    cmd = u''
#    cmd_lmt = ["."]
#    while curr_pos > -1:
#        cmd = line[curr_pos:col]
#        #if len(cmd) and cmd[0] not in cmd_lmt:
#        if len(cmd) and cmd[0].isalnum():
#            curr_pos -= 1
#        else:
#            break
#
#    #end orig code
#    #from me
#    print cmd, curr_pos, col
#    #=======

    #=======

    #changed by me (franz)
    #pos is my current char position in the line
    # now look backwar to the first limiter char '.'
    # example line " ad.sf d.Af|zue" '|' is the cursor position (sure no real case, but only for test)
    cmd_lmt = ["."]
    if forcalltip:
        cmd_lmt = ["("]

    curr_pos = end_pos = line.rfind(cmd_lmt[0], 0, col)
    if curr_pos == -1:
        return "" #nothing to complete

    if forcalltip:
        curr_pos -= 1
        if curr_pos == -1:
            return "" # no calltip


    while curr_pos > -1:
        curr_pos -= 1
        if not line[curr_pos].isalnum():
            if forcalltip:
                #print "hj", line[curr_pos]
                if line[curr_pos] != ".":
                    #print "exit"
                    break
            else:
                if not line[curr_pos] in ["_"]:
                    break

    if curr_pos == -1:
        curr_pos = 0
    else:
        curr_pos += 1

    cmd = line[curr_pos:end_pos]
    #print cmd

    #print "getword ", col, curr_pos, end_pos, cmd

    #=======

    for char in cmd_lmt:
        cmd = cmd.replace(char, u'')

    return cmd.strip()

def _GetCompletionInfo(DrFrame, command, calltip=False):
    """Get Completion list or Calltip
    @return: list or string

    """
    self = DrFrame.GetActiveSTC()

    if command is None or (len(command) and command[0].isdigit()):
        if calltip:
            return u""
        return list()

    try:
        #print "completer"
        cmpl = PyCompleter()
        #print "completer1"

        # Put the files directory on the path so eval has a better
        # chance of getting the proper completions
        fname = self.filename
        if fname:
            fpath = os.path.dirname(fname)
            sys.path.insert(0, fpath)

        cmpl.evalsource(self.GetText(),
                        self.GetCurrentLine())

        #print "completer2"
        if fname:
            sys.path.pop(0)

        if calltip:
            #return cmpl.get_completions(command + '(', '', calltip)
            cmpls = cmpl.get_completions(command + '(', '', calltip)
            if not cmpls:
                DrFrame.SetStatusText("No Calltip found", 3) #so the user knows, he had called the function, but nothing was sound
            else:
                DrFrame.SetStatusText("", 3) #clear possible former entry
            return cmpls
        else:
            # Get Auto-completion List
            #print "completer2a"
            #print "command=", command#, type (command)
            complst = cmpl.get_completions(command)
            #print "completer2a1"
            sigs = list()
            #type = completer.TYPE_UNKNOWN
            type = TYPE_UNKNOWN
            #print "completer2b"
            for sig in complst:
                word = sig['word'].rstrip(u'(.')
                #print "completer2b1"
                if sig['type'] == "function":
                    #type = completer.TYPE_FUNCTION
                    type = TYPE_FUNCTION
                    #print "completer2b2"
                elif sig['type'] == "method":
                    #type = completer.TYPE_METHOD
                    type = TYPE_METHOD
                elif sig['type'] == "class":
                    #type = completer.TYPE_CLASS
                    type = TYPE_CLASS
                elif sig['type'] == "attribute":
                    #type = completer.TYPE_ATTRIBUTE
                    type = TYPE_ATTRIBUTE
                elif sig['type'] == "property":
                    #type = completer.TYPE_PROPERTY
                    type = TYPE_PROPERTY

                #sigs.append(completer.Symbol(word, type))
                sigs.append(Symbol(word, type))
            #print "completer2c"

#                sigs = [ sig['word'].rstrip('(.') for sig in complst ]
            sigs.sort(lambda x, y: cmp(x.Name.upper(), y.Name.upper()))
            if not sigs:
                DrFrame.SetStatusText("No Code Completion found", 3)
            else:
                DrFrame.SetStatusText("", 3)
            return sigs
            #print "completer2d"

    except BaseException, msg:
        dbg("[pycomp][err] _GetCompletionInfo: %s, %s" % \
                  (sys.exc_info()[0], sys.exc_info()[1]))
        if calltip:
            DrFrame.SetStatusText("No Calltip found", 3)
            return u""
        else:
            DrFrame.SetStatusText("No Code Completion found", 3)
            return []



def GetAutoCompList(DrFrame, command):
    """Returns the list of possible completions for a
    command string. If namespace is not specified the lookup
    is based on the locals namespace
    @param command: commadn lookup is done on
    @keyword namespace: namespace to do lookup in

    """
    return _GetCompletionInfo(DrFrame, command)

def OnCompletionInserted(pos, text):
    """Called by the buffer when an autocomp selection has been inserted.
    The completer can override this method to
    @param pos: Position the caret was at before the insertion
    @param text: text that was inserted at pos

    """
    pass


def ShowAutoCompOpt(DrFrame, command):
    """Shows the autocompletion options list for the command
    @param command: command to look for autocomp options for

    """
    #print "ShowAutoCompOpt"
    self = DrFrame.GetActiveSTC()

    pos = self.GetCurrentPos()
    # symList is a list(completer.Symbol)
    symList = GetAutoCompList(DrFrame, command)
    #print "symlist=", symList, type(symList)

    #todo: ask if AutoComp

    # Build a list that can be feed to Scintilla
    lst = map(unicode, symList)


    if not DrFrame.CodeCompletion_UseAutoCompmanager:

        if lst is not None and len(lst):
            self.BeginUndoAction()
            lst = u' '.join(lst)
            #print "symlist1"
            if lst.isspace():
                return
            #print "symlist2=", lst
            #print pos, "before: ", self.GetText()[:pos], "after: ", self.GetText()[pos:]
            #print "self.WordStartPosition(pos, True)", self.WordStartPosition(pos, True)
            #print "pos befor autocompshow", pos - self.WordStartPosition(pos, True)
            pos = self.GetCurrentPos()
            pos1 = self.GetText()[:pos].rfind('.')

            #todo: mit punkt aufgerufen abfragen (auf -1, weil punkt noch nicht da ist)
            #print "pos", pos, pos1
            self.AutoCompSetIgnoreCase(True)
            self.AutoCompSetCancelAtStart(False) #so annoying disapearing of the autocomp list will be avoided

            #self.AutoCompShow(pos - self.WordStartPosition(pos, True), lst)
            self.AutoCompShow(pos - pos1 - 1, lst)

            # Check if something was inserted due to there only being a
            # single choice returned from the completer and allow the completer
            # to adjust caret position as necessary.
            curpos = self.GetCurrentPos()
            if curpos != pos:
                text = self.GetTextRange(pos, curpos)
                OnCompletionInserted(pos, text)
            self.EndUndoAction()
            self.SetFocus()
            #print "ShowAutoCompOpt1"
        #print "ShowAutoCompOpt2"

    else:
        pass
        #global result_autocompmanager
        #print "result_autocompmanager2", result_autocompmanager, dir (result_autocompmanager)
        #print lst
        #print
        #print unicode
        #print
        #print symList
        #print
        #print symList[0], type (symList[0]), dir (symList[0]), symList[0].Name, symList[0].Type, symList[0]._Symbol__name, symList[0]._Symbol__type
        #print symList[0], type (symList[0]), dir (symList[0]), symList[0].Name # , symList[0].Type, symList[0]._Symbol__name, symList[0]._Symbol__type
        #print "result_autocompmanager2", result_autocompmanager, dir (result_autocompmanager)


#
#        command = Frame.shell.GetTextRange(Frame.shell.promptPosEnd, Frame.shell.GetCurrentPos())
#        print command
#        #print Frame.shell, "shell"
#        #print command
#
#        ##todo: integrate this into one function (code almost identical to autcomplete
#        stoppos = Frame.shell.promptPosEnd
#        cpos = Frame.shell.GetCurrentPos()
#        #go back until '.' is found
#        pointavailpos = -1
#        while cpos >= stoppos:
#            if Frame.shell.GetCharAt(cpos) == ord ('.'):
#                pointavailpos = cpos
#                break
#            cpos -= 1
#
#        textbehind = ""
#        #word from non whitespace until '.'
#        if pointavailpos != -1:
#            #look backward for first whitespace char
#            textbehind = Frame.shell.GetTextRange (pointavailpos + 1, Frame.shell.GetCurrentPos())
#            pointavailpos += 1
#
#            #call AutoComplete
#            stoppos = Frame.shell.promptPosEnd
#            textbefore = Frame.shell.GetTextRange(stoppos, pointavailpos)
#
#        print "hi"
##
##
##       #print textbehind
        #dlg = AutoCompManager (Frame.shell, command, textbehind)

        #recalculate textbehind
        line, col = self.GetCurLine()
        col = self.GetColumn(self.GetCurrentPos())
        textbehind = line[line.rfind('.') + 1:col]
        #print "textbehind: ", textbehind

        dlg = AutoCompManager (self, result_autocompmanager, textbehind, symList)
        if dlg.autocompmanagersuccess:
            dlg.ShowModal()
#           #important, else things don't work correctly afterward
            dlg.Destroy()
#
#        print "Hi Autocomplete"
#        for i in symList:
#            print i.Name
#        print "Hi Autocomplete2"
#        print dir (result_autocompmanager)


        #  this are the variable  #symList[0].Name, dir (result_autocompmanager)


def GetCallTip(DrFrame, command):
    """Returns the formatted calltip string for the command.
    If the namespace command is unset the locals namespace is used.
    @param command: command to get calltip for

    """
    # get the relevant text
    alltext = _GetCompletionInfo(DrFrame, command, calltip=True)

    # split the text into natural paragraphs (a blank line separated)
    paratext = alltext.split("\n\n")

    # add text by paragraph until text limit or all paragraphs
    textlimit = 800
    if len(paratext[0]) < textlimit:
        numpara = len(paratext)
        calltiptext = paratext[0]
        ii = 1
        while ii < numpara and \
              (len(calltiptext) + len(paratext[ii])) < textlimit:
            calltiptext = calltiptext + "\n\n" + paratext[ii]
            ii = ii + 1

        # if not all texts are added, add "[...]"
        if ii < numpara:
            calltiptext = calltiptext + "\n[...]"
    # present the function signature only (first newline)
    else:
        calltiptext = alltext.split("\n")[0]

    return calltiptext


def ShowCallTip(DrFrame, command):
    """Shows call tip for given command
    @param command: command to  look for calltips for

    """
    self = DrFrame.GetActiveSTC()

    if self.CallTipActive():
        self.CallTipCancel()

    tip = GetCallTip(DrFrame, command)
    if len(tip):
        curr_pos = self.GetCurrentPos()
        tip_pos = curr_pos - (len(command.split('.')[-1]) + 1)
        fail_safe = curr_pos - self.GetColumn(curr_pos)
        self.CallTipShow(max(tip_pos, fail_safe), tip)



#==========================
#end Code from Cody Precords Editra
#==========================

#my code from pycrust plugin
#it is not working as excped (without access to classinfo, because they are no locals), but nevertheless helpful for sorting and shrinking, when searching

class AutoCompFindTextCtrl (wx.TextCtrl):
    def __init__(self, parent, id, name, pos, size):
        wx.TextCtrl.__init__(self, parent, id, name, pos, size)
        self.SetBackgroundColour(wx.Colour(244, 244, 232))
        self.parent = parent
        self.Bind(wx.EVT_CHAR,  self.OnChar)
        #sys.path.append (os.pardir)


    def OnChar(self, event):
        listctrlkeys = [wx.WXK_DOWN, wx.WXK_UP, wx.WXK_NEXT, wx.WXK_PRIOR]
        kcode = event.GetKeyCode()
        if kcode in listctrlkeys:
            keyindex = listctrlkeys.index (kcode)
            singlestep = False
            pagestep = False
            #singlestep
            if keyindex < 2:
                singlestep = True
                singleinc = False
                if keyindex == 0:
                    singleinc = True
            else:
                #pagestep
                if keyindex < 4:
                    pagestep = True
                    pageinc = False
                    if keyindex == 2:
                        pageinc = True
                else:
                    if keyindex < 6:
                        if event.ControlDown():
                            to_end = False
                            if keyindex ==  4:
                                to_end = True
                    else:
                        sortfname = False
                        if keyindex == 6:
                            sortfname = True

            self.parent.listctrl.SetFocus()

            if keyindex < 6:
                index = -1
                olditem = -1

                itemcount = self.parent.listctrl.GetItemCount()
                #deselect all former selected items
                for i in range (itemcount):
                    index = self.parent.listctrl.GetNextItem(index, wx.LIST_NEXT_ALL, wx.LIST_STATE_SELECTED)
                    if index == -1:
                        break
                    self.parent.listctrl.SetItemState(index, wx.LIST_STATE_FOCUSED , wx.LIST_STATE_SELECTED|wx.LIST_STATE_FOCUSED)
                    olditem = index

                if itemcount > 0:
                    if singlestep:
                        if singleinc:
                            newindex = olditem + 1
                            if newindex >= itemcount:
                                newindex = 0
                        else:
                            newindex = olditem - 1
                            if newindex < 0:
                                newindex = itemcount - 1
                    else:
                        if pagestep:
                            singleitemhight = self.parent.listctrl.GetItemRect(0)[3]
                            clienthight = self.parent.listctrl.GetClientSize()[1] - 3# on windows -3
                            #todo: does it fit on gkt? not so accurate, doesn't matter, should function so halfway
                            visibleitems = (clienthight - singleitemhight) / singleitemhight
                            to_jump = visibleitems -1
                            if to_jump < 1:
                                to_jump = 1
                            if not pageinc:
                                to_jump = - to_jump
                            newindex = olditem + to_jump
                            if newindex >= itemcount:
                                newindex = itemcount - 1
                            if newindex < 0:
                                newindex = 0
                        else:
                            if to_end:
                                newindex = itemcount - 1
                            else:
                                newindex = 0
                    self.parent.listctrl.SetItemState(newindex, wx.LIST_STATE_SELECTED|wx.LIST_STATE_FOCUSED , wx.LIST_STATE_SELECTED|wx.LIST_STATE_FOCUSED)
                    self.parent.listctrl.EnsureVisible(newindex)

        else:
            event.Skip()

        self.SetFocus()

class AutCompManagerListCtrl(wx.ListCtrl, listmix.ListCtrlAutoWidthMixin):
    def __init__(self, parent, ID, pos, size, style):
        wx.ListCtrl.__init__(self, parent, ID, pos, size, style)
        self.SetBackgroundColour(wx.Colour(244, 244, 232))
        listmix.ListCtrlAutoWidthMixin.__init__(self)

class AutoCompManager (wx.Dialog):
    def __init__(self, parent, command, textbehind, symList):
        #print "AutoCompManager"
        wx.Dialog.__init__(self, parent, size=((400, 400)))
        self.btnCancel = wx.Button(self, wx.ID_CANCEL, "Cancel", pos = (50, 340))
        self.btnOk = wx.Button(self, wx.ID_OK, "Ok", pos=(240, 340))
        self.textctrl = AutoCompFindTextCtrl(self, 5001, "", pos=(24, 20), size= (346, 21))
        self.listctrl = AutCompManagerListCtrl(self, 5002, pos=(24, 50), size=(346, 260), style=wx.LC_REPORT|wx.SUNKEN_BORDER|wx.LC_SINGLE_SEL)
        self.listctrl.InsertColumn(0, "Member", wx.LIST_FORMAT_LEFT,  220)
        self.cboxshownonderived = wx.CheckBox(self, 5003, "&Non Derived", pos = (30, 320))
        self.cboxshownonderived.SetValue (False)
        self.cboxshrink = wx.CheckBox(self, 5004, "&Shrink", pos = (280, 320))
        self.cboxshrink.SetValue (True)
        self.shrink = True
        self.nonderived = False
        #self.cboxshownonderived = wx.CheckBox(self,
        ##todo: global variable: exist column widht
        ##if not: set default; are there variables in the config file? => set them: percentage values
        ##drag? set new values or evaluate them on exit dialog

        ##ctrl-page up and down
        ##put this into own method
        index = 0
        self.command = command
        templist=[]


        #temptodo autocomp1
        #templist = parent.interp.getAutoCompleteList(command,
        #                        includeMagic=parent.autoCompleteIncludeMagic,
        #                        includeSingle=parent.autoCompleteIncludeSingle,
        #                        includeDouble=parent.autoCompleteIncludeDouble)
        #print templist[0], type (templist[0]), dir (templist[0])
        self.textbehind = textbehind
        #templist.sort ()
        self.aclist = []
        #for item in templist:
        #    self.aclist.append ([item, ''])

        for i in symList:
            self.aclist.append ([i.Name, ''])
        self.aclist.sort ()

        #print self.aclist
        #case sensitive? option?
        #print "autocompentry"
        import types
        self.autocompmanagersuccess = True
        #try:
        #    cmd = eval(introspect.getRoot(command, '.'), parent.interp.locals)
        #    print command
        #    print introspect.getRoot(command, '.')
        #    #print parent.interp.locals
        #    print cmd
        #    print "type: ", type (cmd)
        #except:
        #    #somthing is wrong
        #    #todo autocomp1
        #    #print "autocompentry2"
        #    #self.autocompmanagersuccess = False
        #    #self.Destroy()
        #    #return
        #    return #wieder weg
        cmd = command

        self.module = False
        self.members = []
        #print cmd, type (cmd)
        if type (cmd) == types.ModuleType:
            self.module = True
            self.SetTitle ("AutoCompManager - module '%s' - total %d" % (cmd.__name__, len (self.aclist)))
        else:
            #print type (cmd)
            #if type (cmd) == types.ClassType:
            try:
                classname = cmd.__class__.__name__
            except:
                classname = cmd.__name__
            self.SetTitle ("AutoCompManager - class '%s' - total %d" % (classname, len (self.aclist)))

        if self.module:
            self.listctrl.InsertColumn(1, "Module", wx.LIST_FORMAT_LEFT,  50)
            #self.members.append ([str(type (cmd))] + dir (cmd))
            self.members.append ([cmd.__name__] + dir (cmd))
        else:
            #print 20*'b'
            self.listctrl.InsertColumn(1, "Class", wx.LIST_FORMAT_LEFT,  50)
            endevaluation = False
            try:
                #print 20*'c', cmd, type(cmd)#, dir (cmd)
                #print cmd.__class__, cmd.__module__, cmd.__str__, cmd.__subclasshook__, cmd.thisown

                cla = cmd.__class__
                #print cla
            except:
                #print 20*'d'
                self.members.append ([cmd.__name__] + dir (cmd))
                endevaluation = True

            #print 20*'e'
            if not endevaluation:

                #end = False
                #print 20*'f'
                if (cla.__base__ == None):
                    self.members.append ([cla.__base__] + dir (cla))
                    #print 20*'g'
                else:
                    #print 20*'h'
                    #while cla.__base__ != None and not end:
                    while cla.__base__ != None:
                        #print cla.__name__, dir (cla.__name__)
    #                    if (cla.__base__ == None):
                        #print 20*'i'
                        if 0:
                            self.members.append ([cla.__base__] + dir (cla))
                        else:

                            #is it a class object?
                            #thanks for this one liner to comp.lang.python
                            lit = set(dir(cla)) - reduce(set.union, [set(dir(base)) for base in cla.__bases__])
                            self.members.append ([cla.__name__] + list (lit))

                        cla = cla.__base__

        if 0: #module == True:
            pass
        else:
            for m in self.members:
                for n in m:
                    if [n, ''] in self.aclist:
                        self.aclist [self.aclist.index([n, ''])] [1] = m[0]

        self.il = wx.ImageList(16, 16)
        self.sm_up = self.il.Add(self.getSmallUpArrowBitmap())
        self.sm_dn = self.il.Add(self.getSmallDnArrowBitmap())
        try:
            self.sm_up = self.il.Add(self.getSmallUpArrowBitmap())
        except:
            self.sm_up = -1
        try:
            self.sm_dn = self.il.Add(self.getSmallDnArrowBitmap())
        except:
            self.sm_dn = -1

        self.listctrl.SetImageList(self.il, wx.IMAGE_LIST_SMALL)
        self.oldsortcolumn = -1

        self.ID_SORTNAME_FOCUS = 1000
        self.ID_SORTMEMBER_FOCUS = 1001
        self.ID_LISTCTRL_FOCUS = 1002
        self.Bind(wx.EVT_TEXT, self.OnKeyDown, id = 5001)
        self.Bind(wx.EVT_LIST_ITEM_ACTIVATED, self.OnItemSelected, id = 5002)
        self.Bind(wx.EVT_LIST_COL_CLICK, self.OnHeaderClick, id = 5002)
        self.Bind(wx.EVT_MENU,  self.OnSortName, id = self.ID_SORTNAME_FOCUS)
        self.Bind(wx.EVT_MENU,  self.OnSortPath, id = self.ID_SORTMEMBER_FOCUS)
        self.Bind(wx.EVT_MENU,  self.OnListCtrlSetFocus, id = self.ID_LISTCTRL_FOCUS)
        self.Bind(wx.EVT_BUTTON, self.OnItemSelected, id = wx.ID_OK)
        self.Bind(wx.EVT_CHECKBOX, self.OnCboxNonDerived, id=5003)
        self.Bind(wx.EVT_CHECKBOX, self.OnCboxShrink, id=5004)
        tbl = wx.AcceleratorTable([(wx.ACCEL_NORMAL, wx.WXK_F2, self.ID_SORTNAME_FOCUS)
                                    ,(wx.ACCEL_ALT, ord('L'), self.ID_LISTCTRL_FOCUS)
                                    ,(wx.ACCEL_NORMAL, wx.WXK_F3, self.ID_SORTMEMBER_FOCUS)])

        self.SetAcceleratorTable(tbl)
        self.textctrl.SetValue (self.textbehind)
        self.textctrl.SetSelection(len (textbehind), len (textbehind))
        self.OnRefreshFileList()

        self.textctrl.SetFocus()
        self.btnOk.SetDefault()

    def OnListCtrlSetFocus(self, event):
        self.listctrlresults.SetFocus()

    def OnCboxNonDerived(self, evt):
        self.nonderived = evt.IsChecked()
        self.OnRefreshFileList()
        #very convenient
        self.textctrl.SetFocus()
        evt.Skip()

    def OnCboxShrink(self, evt):
        self.shrink = evt.IsChecked()
        #only here, it will make sense to update the Listctrl immediatly
        if len (self.textctrl.GetValue()) > 0:
            if self.textctrl.GetValue()[0] != '*':
                self.OnRefreshFileList()
        self.textctrl.SetFocus()
        evt.Skip()


    def OnItemSelected (self, event):
        if self.listctrl.GetItemCount () > 0:
            nItem = -1
            for i in range (self.listctrl.GetItemCount()):
                nItem = self.listctrl.GetNextItem(nItem, wx.LIST_NEXT_ALL, wx.LIST_STATE_SELECTED)
                if nItem != -1:
                    break

            a = self.getColumnText(nItem, 0)
        #self.textbehind
        curpos = self.GetParent().GetCurrentPos()
        self.GetParent().SetSelection (curpos - len (self.textbehind), curpos)
        self.GetParent().ReplaceSelection('')
        self.GetParent().AddText(a)
        #self.GetParent().write(a)
        self.Destroy()

    def OnKeyDown (self, event):
        self.OnRefreshFileList()

    def getColumnText(self, index, col):
        item = self.listctrl.GetItem(index, col)
        return item.GetText()

    def OnRefreshFileList (self):
        self.listctrl.DeleteAllItems()
        txtFilePattern = self.textctrl.GetValue()
        import re
        try:
            if txtFilePattern != '':
                if txtFilePattern[0] == '=':
                    u = re.compile('.' + txtFilePattern[1:], re.IGNORECASE)
                elif txtFilePattern[0] == '*':
                    u = re.compile('.' + txtFilePattern, re.IGNORECASE)
                else:
                    txtFilePattern = txtFilePattern.replace ('.', '\\.')
                    txtFilePattern = txtFilePattern.replace ('*', '.*')
                    u = re.compile('^' + txtFilePattern, re.IGNORECASE)
            else:
                u = re.compile('^' + self.textctrl.GetValue(), re.IGNORECASE)
        except:
            #invalid regex pattern
            return

        #shrink?
        shrink = True
        #shrinkatanyrate, if wildcard search
        wildcardsearch = False
        if len (txtFilePattern) > 0:
            if txtFilePattern[0] == '*':
                wildcardsearch = True
        if not wildcardsearch and not self.shrink:
            shrink = False

        ##nur wenn nicht shrink
        ##force parameter?

        index = 0
        self.listfiles = []
        for i in self.aclist:

            #print i[0], txtFilePattern
            f = u.search (i[0])
            #print i
            if not shrink or f:
                if self.nonderived:
                    #print i [1]#, self.members [0][0]
                    if i [1] != self.members [0][0]:
                        continue
                self.listfiles.append (i)

                self.listctrl.InsertImageStringItem(index, self.listfiles[index][0], -1)
                self.listctrl.SetStringItem(index, 1, self.listfiles[index][1])
                #print "%30s %s" % (self.listfiles[index][0], self.listfiles[index][1])
                self.listctrl.SetItemData(index, index)
                index += 1



        if not self.module:
            #otherwise not necessary
            for i in range (len(self.listfiles)):
                item = self.listctrl.GetItem (i)
                colour = wx.Colour(64, 64, 64)
                t = self.getColumnText(i, 1)
                #print t
                if t == "Window":
                    colour = wx.Colour(0, 128, 0)
                elif t == "EvtHandler":
                    colour = wx.Colour(0, 0, 128)
                elif t == "TopLevelWindow":
                    colour = wx.Colour(255, 128, 0)
                elif t == self.members[0][0]:
                    #colour = wx.Colour(128, 0, 0)
                    colour = wx.BLACK
                    item.SetFont(wx.Font(wx.DEFAULT, wx.DEFAULT, wx.NORMAL, wx.BOLD))

                item.SetTextColour(colour)
                self.listctrl.SetItem(item)
        #print self.listctrl.GetItemCount()
        ##todo: accelerate output of wx namespace, but how? over 3000 entries
        self.listctrl.SetItemState(0, wx.LIST_STATE_SELECTED|wx.LIST_STATE_FOCUSED , wx.LIST_STATE_SELECTED|wx.LIST_STATE_FOCUSED)
        if self.oldsortcolumn != -1:
            self.SortHeader(False)

        if not shrink:
            #no wildcardsearch
            foundindex = 0
            if self.listctrl.GetItemCount () > 0:
                for i in range (self.listctrl.GetItemCount()):
                    teststr = self.listctrl.GetItemText (i)
                    #print txtFilePattern, teststr[:len(txtFilePattern)]
                    if txtFilePattern.lower() == teststr[:len(txtFilePattern)].lower():
                        foundindex = i
                        break
                self.listctrl.SetItemState(foundindex, wx.LIST_STATE_SELECTED|wx.LIST_STATE_FOCUSED , wx.LIST_STATE_SELECTED|wx.LIST_STATE_FOCUSED)
                self.listctrl.EnsureVisible(foundindex)
                ##hack to bring the selected item to the middle of the display

                ##1 is it below the middle? and is enough down under to scroll to middle?
                ##2 calculate distance and scroll
                ##hittest?
                #self.listctrl.ScrollList (0, 20)
                #self.listctrl.SetItemPosition (foundindex, ((0, 50)))
                #print self.listctrl.HitTest((0,20), wx.LIST_HITTEST_ONITEM)
                #print self.listctrl.HitTest(wx.Point(0,20), wx.LIST_HITTEST_ONITEM)
                ##print self.listctrl.HitTest(wx.Point(0,20))
                ##print self.listctrl.GetTopItem()
                ##print self.listctrl.GetItemRect(20)
                ##print self.listctrl.GetCountPerPage()

                    #nothing found

#                    nItem = self.listctrl.GetNextItem(nItem, wx.LIST_NEXT_ALL, wx.LIST_STATE_SELECTED)
#                    if nItem != -1:
#                        break
#                    print nItem
            ##jump to first matching entry
        #wx.CallAfter (self.GetParent().autoCallTipShow, self.command, False, True)

    def OnSortName (self, event):
        self.nCol = 0
        self.SortHeader()

    def OnSortPath (self, event):
        self.nCol = 1
        self.SortHeader()

    def OnHeaderClick(self, event):
        self.nCol = event.GetColumn()
        self.SortHeader()
        event.Skip()


    def columnSorter(self, key1, key2):
        #lowercase is best solution
        if not self.sort_asc:
            #isn't this cool?
            key1, key2 = key2, key1
        item1 = self.listfiles[key1][self.nCol].lower()
        item2 = self.listfiles[key2][self.nCol].lower()
        if item1 == item2:
            return 0
        elif item1 < item2:
            return -1
        else:
            return 1

    def SortHeader(self, newsort = True):
        self.reorderd = True
        if newsort:
            if self.oldsortcolumn != -1:
                self.listctrl.ClearColumnImage(self.oldsortcolumn)

            if self.oldsortcolumn != self.nCol:
                self.sort_asc = True
                self.oldsortcolumn = self.nCol
            else:
                self.sort_asc = not self.sort_asc

            if self.sort_asc:
                idx = self.sm_up
            else:
                idx = self.sm_dn
            self.listctrl.SetColumnImage(self.nCol, idx)
        else:
            if self.oldsortcolumn == -1:
                return
        self.listctrl.SortItems(self.columnSorter)

        nItem = self.listctrl.GetNextItem(-1, wx.LIST_NEXT_ALL, wx.LIST_STATE_SELECTED)
        self.listctrl.EnsureVisible(nItem)



    def getSmallUpArrowBitmap(self):
        return wx.BitmapFromImage(self.getSmallUpArrowImage())

    def getSmallUpArrowImage(self):
        stream = cStringIO.StringIO(self.getSmallUpArrowData())
        return wx.ImageFromStream(stream)

    def getSmallDnArrowBitmap(self):
        return wx.BitmapFromImage(self.getSmallDnArrowImage())

    def getSmallDnArrowImage(self):
        stream = cStringIO.StringIO(self.getSmallDnArrowData())
        return wx.ImageFromStream(stream)



    def getSmallUpArrowData(self):
        return \
'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x10\x00\x00\x00\x10\x08\x06\
\x00\x00\x00\x1f\xf3\xffa\x00\x00\x00\x04sBIT\x08\x08\x08\x08|\x08d\x88\x00\
\x00\x00<IDATx\x9ccddbf\xa0\x040Q\xa4{h\x18\xf0\xff\xdf\xdf\xffd\x1b\x00\xd3\
\x8c\xcf\x10\x9c\x06\xa0k\xc2e\x08m\xc2\x00\x97m\xd8\xc41\x0c \x14h\xe8\xf2\
\x8c\xa3)q\x10\x18\x00\x00R\xd8#\xec\x95{\xc4\x11\x00\x00\x00\x00IEND\xaeB`\
\x82'


    def getSmallDnArrowData(self):
        return \
"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x10\x00\x00\x00\x10\x08\x06\
\x00\x00\x00\x1f\xf3\xffa\x00\x00\x00\x04sBIT\x08\x08\x08\x08|\x08d\x88\x00\
\x00\x00HIDATx\x9ccddbf\xa0\x040Q\xa4{\xd4\x00\x06\x06\x06\x06\x06\x16t\x81\
\xff\xff\xfe\xfe'\xa4\x89\x91\x89\x99\x11\xa7\x0b\x90%\ti\xc6j\x00>C\xb0\x89\
\xd3.\x10\xd1m\xc3\xe5*\xbc.\x80i\xc2\x17.\x8c\xa3y\x81\x01\x00\xa1\x0e\x04e\
\x1d\xc4;\xb7\x00\x00\x00\x00IEND\xaeB`\x82"



#end my code from pycrust plugin
#=============================

def OnAbout(DrFrame):
    AboutString = '''CodeCompletion:
Version: 0.3.0 (Franz Steinhaeusler)
complete rewrite: large parts of code are taken from Cody Precord's Editra
thanks
Experimental AutoCompManager (shows a listbox, which is sortable)
it is a long plugin, but I want to keep it in one single file, as all other plugins
anyway it is the only longer plugin


Version: 0.2.3

By Antonio Barbosa

By Daniel Pozmanter (As of Version 0.0.3)

By Tom De Muer (Versions 0.0.0 - 0.0.2)

Released under the GPL.

Credits (0.0.3 + ):
BugFix, Thanks Franz Steinhausler
Bug-Report, Thanks Franz Steinhausler
Bug-Report with Fix, Thanks Franz Steinhausler

Credits (0.0.0 - 0.0.2):Daniel Pozmanter
For useful suggestions and writing AutoComplete on which
the code for this plugin is based on.
Franz Steinhaeusler and Dan Kruger for bug fixes and improvements.'''
    DrFrame.ShowMessage(AboutString, "About")

def OnHelp(DrFrame):
    helpText = '''CodeCompletion Version 0.3.0

Bug reports/suggestions are welcome at the DrPython forums.'''

    DrFrame.ShowMessage(helpText, "CodeCompletion Help")

#def OnPreferences(DrFrame):
#    answer = DrFrame.Ask('Would you like CodeCompletion Enabled by Default?', 'CodeCompletion')
#
#    pfile = DrFrame.pluginspreferencesdirectory + "/CodeCompletion.preferences.dat"
#    f = file(pfile, 'wb')
#    f.write(str(int(answer)))
#    f.close()


class CodeCompletionPrefsDialog(wx.Dialog):

    def __init__(self, parent, id):

        wx.Dialog.__init__(self, parent, id, "Code Completion", wx.Point(50, 50), \
                        (200, 200), wx.DEFAULT_DIALOG_STYLE | wx.MAXIMIZE_BOX | wx.THICK_FRAME | wx.RESIZE_BORDER)

        self.parent = parent

        self.chkCodeCompletion = wx.CheckBox(self, -1, "")
        self.chkCodeCompletion.SetValue(parent.CodeCompletion)
        self.chkCodeCompletion_UseAutoCompmanager = wx.CheckBox(self, -1, "")
        self.chkCodeCompletion_UseAutoCompmanager.SetValue(parent.CodeCompletion_UseAutoCompmanager)

        self.theSizer = wx.FlexGridSizer(0, 3, 5, 10)

        self.theSizer.Add(wx.StaticText(self, -1, "   "), 1, wx.SHAPED)
        self.theSizer.Add(wx.StaticText(self, -1, "   "), 1, wx.SHAPED)
        self.theSizer.Add(wx.StaticText(self, -1, "   "), 1, wx.SHAPED)

        self.theSizer.Add(wx.StaticText(self, -1, "Code Completion default On:"),1,wx.GROW)
        self.theSizer.Add(self.chkCodeCompletion, 1, wx.SHAPED)
        self.theSizer.Add(wx.StaticText(self, -1, "   "), 1, wx.SHAPED)

        self.theSizer.Add(wx.StaticText(self, -1, "Use AutoComp Manager:"),1,wx.GROW)
        self.theSizer.Add(self.chkCodeCompletion_UseAutoCompmanager, 1, wx.SHAPED)
        self.theSizer.Add(wx.StaticText(self, -1, "   "), 1, wx.SHAPED)

        self.theSizer.Add(wx.StaticText(self, -1, "   "), 1, wx.SHAPED)
        self.theSizer.Add(wx.StaticText(self, -1, "   "), 1, wx.SHAPED)
        self.theSizer.Add(wx.StaticText(self, -1, "   "), 1, wx.SHAPED)

        self.buttonSizer = wx.BoxSizer(wx.HORIZONTAL)

        self.btnCancel = wx.Button(self, wx.ID_CANCEL, "&Close")
        self.btnSave = wx.Button(self, wx.ID_OK, "&Save")
        self.btnCancel.SetDefault()

        self.buttonSizer.Add(self.btnCancel, 1, wx.SHAPED)
        self.buttonSizer.Add(self.btnSave, 1, wx.GROW)

        self.theSizer.Add(self.buttonSizer, 0, wx.SHAPED | wx.ALIGN_CENTER)
        self.theSizer.Add(wx.StaticText(self, -1, "   "), 0, wx.SHAPED | wx.ALIGN_CENTER)
        self.theSizer.Add(wx.StaticText(self, -1, "   "), 0, wx.SHAPED | wx.ALIGN_CENTER)

        self.SetAutoLayout(True)
        self.SetSizer(self.theSizer)

        if parent.PLATFORM_IS_WIN:
            self.SetSizerAndFit(self.theSizer)

        self.Bind(wx.EVT_BUTTON,  self.OnbtnClose, id = wx.ID_CANCEL)
        self.Bind(wx.EVT_BUTTON,  self.OnbtnSave, id = wx.ID_OK)

    def OnbtnClose(self, event):
        self.parent.CodeCompletion= int(self.chkCodeCompletion.GetValue())
        self.parent.CodeCompletion_UseAutoCompmanager = int(self.chkCodeCompletion_UseAutoCompmanager.GetValue())
        self.EndModal(0)

    def OnbtnSave (self, event):
        self.parent.CodeCompletion= int(self.chkCodeCompletion.GetValue())
        self.parent.CodeCompletion_UseAutoCompmanager = int(self.chkCodeCompletion_UseAutoCompmanager.GetValue())
        f = file(self.parent.pluginspreferencesdirectory + "/CodeCompletion.preferences.dat", 'w')
        f.write("<codecompletion.codecompletion>" + str(self.parent.CodeCompletion) + "</codecompletion.codecompletion>\n")
        f.write("<codecompletion.useautocompmanager>" + str(self.parent.CodeCompletion_UseAutoCompmanager) + "</codecompletion.useautocompmanager>\n")
        f.close()

def OnPreferences(DrFrame):
    d = CodeCompletionPrefsDialog(DrFrame, -1)
    d.ShowModal()
    d.Destroy()

def Plugin(DrFrame):


    def OnHideCallTip(event):
        event.Skip()
        stc = DrFrame.GetActiveSTC()
        stc.CallTipCancel()

    def CallTip(Manually=False):

        stc = DrFrame.GetActiveSTC()
        if Manually == False:
            stc.AddText("(")
            wx.Yield()

        if stc.AutoCompActive():
            stc.AutoCompCancel()
        command = GetCommandStr(DrFrame, forcalltip=True)
        ShowCallTip(DrFrame, command)

    def OnCallTipManually(event):
        #print "OnCallTip Manually"
        if DrFrame.GetActiveSTC().filetype != 0:
            event.Skip()
            return
        CallTip(True)

    def OnCallTip(event):
        #print "OnCallTip"
        if not DrFrame.CodeCompletion or DrFrame.GetActiveSTC().filetype != 0:
            event.Skip()
            return
        CallTip()

    def OnAutoCompleteManually(event):
        #print "OnAutoCompleteManually"
        if DrFrame.GetActiveSTC().filetype != 0:
            event.Skip()
            return
        AutoComplete(True)

    def OnAutoComplete(event):
        if not DrFrame.CodeCompletion or DrFrame.GetActiveSTC().filetype != 0:
            event.Skip()
            return
        AutoComplete()
        #event.Skip()

    def AutoComplete(Manually=False):
        stc = DrFrame.GetActiveSTC()
        if Manually==False:
            stc.AddText(".")
            wx.Yield()

        if stc.AutoCompActive():
            stc.AutoCompCancel()

        if stc.CallTipActive():
            stc.CallTipCancel()

        ##stc.AutoCompSetIgnoreCase(True) #????


        ###begin cody precord editra
        uchr = "."
        command = GetCommandStr(DrFrame) + uchr
        ShowAutoCompOpt(DrFrame, command)

        ###end cody precord editra

    def ShowCurrentCodeCompletionState():
        menubar = DrFrame.optionsmenu.GetMenuBar()
        menubar.FindItemById(ID_ONACTIVATE_CODECOMPLETION).SetText(['Enable', 'Disable'][DrFrame.CodeCompletion] + " Automatic Code Completion")
        DrFrame.SetStatusText("Code Completition is now " + ["Disabled", "Enabled"] [DrFrame.CodeCompletion] + "!", 3)

    def OnToggleCodeCompletion(event):

        DrFrame.CodeCompletion = not DrFrame.CodeCompletion
        ShowCurrentCodeCompletionState()

    DrFrame.CodeCompletion = True
    DrFrame.CodeCompletion_UseAutoCompmanager = False
    #menutext = 'Disable CodeCompletion'
    #Prefs:
#    pfile = DrFrame.pluginspreferencesdirectory + "/CodeCompletion.preferences.dat"
#    if os.path.exists(pfile):
#        f = file(pfile, 'rb')
#        t = f.read().strip()
#        f.close()
#        try:
#            DrFrame.CodeCompletion = int(t)
##            if not DrFrame.CodeCompletion:
##                menutext = 'Enable CodeCompletion'
#        except:
#            pass
#
    if os.path.exists(DrFrame.pluginspreferencesdirectory + "/CodeCompletion.preferences.dat"):
        f = file(DrFrame.pluginspreferencesdirectory + "/CodeCompletion.preferences.dat", 'r')
        text = f.read()
        f.close()
        DrFrame.CodeCompletion = drPrefsFile.GetPrefFromText(DrFrame.CodeCompletion, text, "codecompletion.codecompletion", True)
        DrFrame.CodeCompletion_UseAutoCompmanager = drPrefsFile.GetPrefFromText(DrFrame.CodeCompletion_UseAutoCompmanager, text, "codecompletion.useautocompmanager", True)
        #print DrFrame.CodeCompletion, DrFrame.CodeCompletion_UseAutoCompmanager


    try:
        DrFrame.CodeCompletionLoadFlag
    except:
        DrFrame.CodeCompletionLoadFlag = 1

        ID_ONACTIVATE_CODECOMPLETION = DrFrame.GetNewId()
        ID_ONSHOW_CODECOMPLETION = DrFrame.GetNewId()
        ID_ONSHOW_CALLTIPS = DrFrame.GetNewId()


        #TODO preferences: do not
        DrFrame.AddKeyEvent(OnAutoComplete, ord('.'))
#        DrFrame.AddKeyEvent(OnAutoCompleteManually, wx.WXK_SPACE,Control=1)
        DrFrame.AddKeyEvent(OnCallTip, ord('('), Shift=1)
        DrFrame.AddKeyEvent(OnHideCallTip, ord(')'), Shift=1)

        DrFrame.Bind(wx.EVT_MENU, OnToggleCodeCompletion, id = ID_ONACTIVATE_CODECOMPLETION)
        DrFrame.Bind(wx.EVT_MENU, OnAutoCompleteManually, id = ID_ONSHOW_CODECOMPLETION)
        DrFrame.Bind(wx.EVT_MENU, OnCallTipManually, id = ID_ONSHOW_CALLTIPS)

        DrFrame.AddPluginFunction("CodeCompletion", "Toggle Code Completion", OnToggleCodeCompletion)
        DrFrame.AddPluginFunction("CodeCompletion", "Code Complete Manually", OnAutoCompleteManually)
        DrFrame.AddPluginFunction("CodeCompletion", "Call Tip Manually", OnCallTipManually)

        DrFrame.LoadPluginShortcuts('CodeCompletion')

        #menutext = DrFrame.GetPluginMenuLabel('CodeCompletion', 'Toggle Code Completion', menutext)

        #DrFrame.togglecodecompletion = wx.MenuItem(DrFrame.optionsmenu, ID_TOGGLE_CODE_COMPLETION, menutext)

        DrFrame.optionsmenu.AppendSeparator()
        #DrFrame.optionsmenu.AppendItem(DrFrame.togglecodecompletion)
        DrFrame.optionsmenu.Append(ID_ONACTIVATE_CODECOMPLETION, DrFrame.GetPluginMenuLabel('CodeCompletion', 'Toggle Code Completion', 'Toggle Code Completion'))
        DrFrame.optionsmenu.Append(ID_ONSHOW_CODECOMPLETION, DrFrame.GetPluginMenuLabel('CodeCompletion', 'Code Complete Manually', 'Code Complete Manually'))
        DrFrame.optionsmenu.Append(ID_ONSHOW_CALLTIPS, DrFrame.GetPluginMenuLabel('CodeCompletion', 'Call Tip Manually', 'Call Tip Manually'))

        ShowCurrentCodeCompletionState()

    #text
    #autocome=> wenn preferences und call manually
