"""Set the current Windows user's credential for Bianjing's lecturer."""
import argparse
import ctypes as c
from ctypes import wintypes as w
import getpass
import re
import sys

TARGET = 'Bianjing/SiliconFlow'
class Credential(c.Structure):
    _fields_ = [('Flags',w.DWORD),('Type',w.DWORD),('TargetName',w.LPWSTR),('Comment',w.LPWSTR),
                ('LastWritten',w.FILETIME),('CredentialBlobSize',w.DWORD),('CredentialBlob',c.c_void_p),
                ('Persist',w.DWORD),('AttributeCount',w.DWORD),('Attributes',c.c_void_p),
                ('TargetAlias',w.LPWSTR),('UserName',w.LPWSTR)]

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--dry',action='store_true')
    parser.add_argument('--replace',action='store_true')
    args=parser.parse_args()
    vault=c.WinDLL('advapi32',use_last_error=True)
    ptr=c.POINTER(Credential)()
    exists=vault.CredReadW(TARGET,1,0,c.byref(ptr))
    if exists:vault.CredFree(ptr)
    if args.check:
        print('Available' if exists else 'Not configured')
        return
    if exists and not args.replace and not args.dry:sys.exit('Already present. Use --replace to update.')
    if not sys.stdin.isatty():sys.exit('Need a private interactive console.')
    data=getpass.getpass('SiliconFlow key (hidden): ').strip()
    if not re.fullmatch(r'[A-Za-z0-9_-]{20,256}',data):sys.exit('Invalid length or character.')
    if args.dry:
        print('Input accepted')
        return
    # UTF-16LE, no terminating NUL. Persist only for this user's local sign-ins.
    buf=c.create_unicode_buffer(data)
    item=Credential(Type=1,TargetName=TARGET,CredentialBlobSize=2*len(data),
                    CredentialBlob=c.addressof(buf),Persist=2,UserName='Bianjing')
    if not vault.CredWriteW(c.byref(item),0):
        sys.exit('Write failed (%d)' % c.get_last_error())
    c.memset(c.addressof(buf),0,c.sizeof(buf))
    print('Saved to Windows Credential Manager.')
if __name__=='__main__':main()
