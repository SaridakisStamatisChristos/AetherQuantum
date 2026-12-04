"""Python-level network denial for qualification only; loaded in child interpreters."""
import sys,os
def deny(event,args):
    if event in ("socket.connect","socket.connect_ex","socket.getaddrinfo","socket.gethostbyname","socket.gethostbyaddr","socket.getnameinfo","socket.sendto"):
        raise PermissionError("offline qualification blocked network operation: "+event)
sys.addaudithook(deny)
os.environ["AETHER_OFFLINE_GUARD_ACTIVE"]="1"
