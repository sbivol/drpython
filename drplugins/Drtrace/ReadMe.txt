# ---------------------------------------------------------------
# Displays object and methods of his class.
# 
# Comunicates with DrPython-Plugin using sockects.
#
# Move mousepointer to object to be inspected and press Alt-Key 
# and then choose on the pop-up, one of methods.
#
# DrPython displays first code line of selected method
#
# AB 22 Nov 2007 antonio.a.barbosa@gmail.com
# ---------------------------------------------------------------




	#Insert in the main class of main script:
		self.Bind(wx.EVT_KEY_DOWN, self.OnKeyPress) #Debug

	# --------------------------------------------------
	def OnKeyPress(self, event): #DEBUG
		if event.AltDown()==False:	
		#if (event.ControlDown() and event.KeyCode == ord('T'))==False:	
			event.Skip()
			return
		import inspect
		import socket
		obj = wx.FindWindowAtPointer()
		pos=obj.GetPosition()
		name=obj.GetName()+'  '+obj.GetLabel()
		A=[name]
		A.append('---------------')
		parent=obj.GetParent()
		bases= parent.__class__.__bases__[0]
		methodList =[]
		for method  in dir (parent):
			try:
				if method  not in dir (bases) and callable(getattr(parent, method)):
					A.append('Method: '+method)
			except:
				A.append('ERR Method: '+method)
		self.r=-1
		def m(event, self=self):
			self.r=event.GetId()
		menu = wx.Menu()
		i=0
		menu.Append(i, "TRACE:")
		i+=1
		for s in A:
			menu.Append(i, s)
			self.Bind(wx.EVT_MENU, m, id=i)
			i+=1
		try:
			obj.PopupMenu(menu, pos)
		except:
			return
		menu.Destroy()
		if self.r>0:
			choice= A[self.r-1]
		else:
			choice= ''        
		myattr=choice.split()
		if len(myattr)<2:
			event.Skip()
			return
		if myattr[0]=='Method:':
			s=getattr(parent,myattr[1])
			script=inspect.getsourcefile(s)
			line=inspect.getsourcelines(s)[1]
			print 'TRACE ---->[%s]  %s  Script: "%s" line %d' %(name,method,script, line)
			mess= '%s|%d' %(script, line)
			mySocket = socket.socket ( socket.AF_INET, socket.SOCK_STREAM )
			mySocket.connect ( ( 'localhost', 12345 ) )
			mySocket.send ( mess )
			mySocket.close()
	# --------------------------------------------------
