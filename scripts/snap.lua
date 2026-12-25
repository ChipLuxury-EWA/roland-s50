local t=0
emu.register_frame_done(function() t=t+1; if t==1100 then manager.machine.video:snapshot() end end)
