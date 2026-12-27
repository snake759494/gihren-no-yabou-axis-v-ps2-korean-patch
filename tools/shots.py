"""shots.py 이름=순서 ... : 버튼 순서를 누른 뒤 PCSX2 스크린샷을 shots/이름.png 로"""
import sys,os;sys.path.insert(0,'tools');import emu,pad
for a in sys.argv[1:]:
    n,s=a.split('=',1)
    if s:pad.seq(s)
    emu.snap('shots/%s.png'%n,(1024,576) if n.endswith('wide') else (1280,960))
