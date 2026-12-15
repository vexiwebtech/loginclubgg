"""Set the VDD (primary) display's per-monitor DPI scaling to ~125% WITHOUT a logoff."""
import ctypes
from ctypes import wintypes
u = ctypes.windll.user32
QDC_ONLY_ACTIVE_PATHS = 0x2
class LUID(ctypes.Structure):
    _fields_ = [("LowPart", wintypes.DWORD), ("HighPart", wintypes.LONG)]
class DISPLAYCONFIG_PATH_SOURCE_INFO(ctypes.Structure):
    _fields_ = [("adapterId", LUID), ("id", wintypes.DWORD), ("modeInfoIdx", wintypes.DWORD), ("statusFlags", wintypes.DWORD)]
class DISPLAYCONFIG_PATH_TARGET_INFO(ctypes.Structure):
    _fields_ = [("adapterId", LUID), ("id", wintypes.DWORD), ("modeInfoIdx", wintypes.DWORD), ("outputTechnology", wintypes.DWORD), ("rotation", wintypes.DWORD), ("scaling", wintypes.DWORD), ("refreshRate_num", wintypes.DWORD), ("refreshRate_den", wintypes.DWORD), ("scanLineOrdering", wintypes.DWORD), ("targetAvailable", wintypes.BOOL), ("statusFlags", wintypes.DWORD)]
class DISPLAYCONFIG_PATH_INFO(ctypes.Structure):
    _fields_ = [("sourceInfo", DISPLAYCONFIG_PATH_SOURCE_INFO), ("targetInfo", DISPLAYCONFIG_PATH_TARGET_INFO), ("flags", wintypes.DWORD)]
class DISPLAYCONFIG_MODE_INFO(ctypes.Structure):
    _fields_ = [("infoType", wintypes.DWORD), ("id", wintypes.DWORD), ("adapterId", LUID), ("data", ctypes.c_byte * 64)]
GetDisplayConfigBufferSizes = u.GetDisplayConfigBufferSizes
QueryDisplayConfig = u.QueryDisplayConfig
DisplayConfigGetDeviceInfo = u.DisplayConfigGetDeviceInfo
DisplayConfigSetDeviceInfo = u.DisplayConfigSetDeviceInfo
GET_DPI, SET_DPI = -3, -4
class HDR(ctypes.Structure):
    _fields_ = [("type", ctypes.c_int), ("size", wintypes.DWORD), ("adapterId", LUID), ("id", wintypes.DWORD)]
class GET(ctypes.Structure):
    _fields_ = [("header", HDR), ("minScaleRel", ctypes.c_int), ("curScaleRel", ctypes.c_int), ("maxScaleRel", ctypes.c_int)]
class SET(ctypes.Structure):
    _fields_ = [("header", HDR), ("scaleRel", ctypes.c_int)]
DPI_VALS = [100,125,150,175,200,225,250,300,350,400,450,500]
np_, nm_ = wintypes.UINT(), wintypes.UINT()
GetDisplayConfigBufferSizes(QDC_ONLY_ACTIVE_PATHS, ctypes.byref(np_), ctypes.byref(nm_))
paths = (DISPLAYCONFIG_PATH_INFO*np_.value)(); modes=(DISPLAYCONFIG_MODE_INFO*nm_.value)()
QueryDisplayConfig(QDC_ONLY_ACTIVE_PATHS, ctypes.byref(np_), paths, ctypes.byref(nm_), modes, None)
for p in paths[:np_.value]:
    g=GET(); g.header.type=GET_DPI; g.header.size=ctypes.sizeof(g); g.header.adapterId=p.sourceInfo.adapterId; g.header.id=p.sourceInfo.id
    if DisplayConfigGetDeviceInfo(ctypes.byref(g))!=0: continue
    cur_idx=-g.minScaleRel
    try: cur=DPI_VALS[cur_idx]
    except Exception: cur=100
    rel=DPI_VALS.index(125)-cur_idx
    print(f"source id={p.sourceInfo.id} cur={cur}% -> set rel={rel} (125%)")
    s=SET(); s.header.type=SET_DPI; s.header.size=ctypes.sizeof(s); s.header.adapterId=p.sourceInfo.adapterId; s.header.id=p.sourceInfo.id; s.scaleRel=rel
    print("  SetDPI ->", DisplayConfigSetDeviceInfo(ctypes.byref(s)), "(0=success)")
