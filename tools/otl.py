"""otl.py : 지금 화면이 프림을 넣는 층(DBG=1 로 만든 와이드 패치가 0xC0600 에 남긴 것)"""
import sys;sys.path.insert(0,'tools');import pine,time
p=pine.P();p.write(0xC0600,bytes(256));time.sleep(.5);print([k for k,v in enumerate(p.read(0xC0600,256)[:256]) if v])
