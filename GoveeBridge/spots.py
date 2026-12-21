import base64
import ipaddress, json, socket, time, struct

def send(sock, address, name, **data):
    payload = dict(msg=dict(cmd=name, data=data))
    sock.sendto(json.dumps(payload).encode(), address)

def discover(sock):
    found = set()
    for _ in range(3):
        send(sock, ('239.255.255.250',4001), 'scan', account_topic='reserve')
        end = time.monotonic()+1
        while time.monotonic()<end:
            sock.settimeout(max(.01,end-time.monotonic()))
            try:
                b, peer = sock.recvfrom(4096)
                msg = json.loads(b)['msg']
                if msg['cmd']=='scan' and msg['data']['sku']=='H8066':
                    found.add(peer[0])
            except socket.timeout:
                break
            except (ValueError,KeyError,TypeError):
                continue
    print("H8066 found:", sorted(found) or "None. Check Wi-Fi and LAN Control.")
    if len(found)==1:
        return found.pop()
    return input("Enter the Govee controller IPv4 address from your router: ").strip()

def decode(b):
    if len(b)<10:
        return
    flags,seq,kind,dest,offset,length=struct.unpack('!BBBBIH',b[:10])
    start=14 if flags & 16 else 10
    if flags & 0xce != 0x40 or dest not in (1,255) or length not in (3,12) or len(b)<start+length:
        return
    return tuple(b[start:start+length])

class Lights:
    def __init__(self,sock,ip):
        self.sock,self.dest=sock,(ip,4003)
    def command(self,cmd,**data):
        send(self.sock,self.dest,cmd,**data)
    def start(self,level):
        self.command('turn',value=1)
        time.sleep(.18)
        self.command('brightness',value=level)
        time.sleep(.18)
    def rgb(self,c):
        if not any(c):
            self.command('turn',value=0)
        elif len(c)==3:
            self.command('colorwc',color=dict(zip('rgb',c)),colorTemInKelvin=0)
        else:
            for i in range(4):
                frame=bytearray(20)
                frame[:4]=bytes.fromhex('33 05 15 01')
                frame[4:7]=bytes(c[i*3:i*3+3])
                frame[12]=1<<i
                for v in frame[:19]:
                    frame[19]^=v
                self.command('ptReal',command=[base64.b64encode(frame).decode('ascii')])
                time.sleep(.06)
        print('Sent',len(c),'channels',*c,flush=True)
    def test(self):
        self.start(40)
        try:
            self.rgb((50,50,50))
            time.sleep(1)
            c=(255,0,0, 0,255,0, 0,0,255, 255,180,0)
            for i in range(4):
                print('Look for four simultaneous colors. Red should move each round.')
                self.rgb(c)
                time.sleep(3)
                c=c[-3:]+c[:-3]
        finally:
            self.rgb((0,0,0))
        print('Test finished. Only change xLights if four distinct colors appeared together and rotated.')

def bridge(lights):
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as d:
        d.bind(('127.0.0.1',4048))
        print('Listening on 127.0.0.1:4048 | Ctrl+C stops. Last color holds if output stops.',flush=True)
        d.settimeout(.08)
        last=pending=None
        sent=-100
        report=time.monotonic()+4
        count=valid=0
        detail=''
        while True:
            try:
                b=d.recv(65535)
            except socket.timeout:
                b=None
            now=time.monotonic()
            if b is not None:
                count+=1
                c=decode(b)
                if c is not None:
                    pending=c
                    valid+=1
                    detail=str(len(c))+' channels | '+str(c)
                elif not valid:
                    detail='Ignored packet header '+b[:10].hex()
            if now>=report:
                print('DDP packets',count,'| RGB frames',valid,'|',detail if count else 'No data. Check Output to Lights, Active, and IP.',flush=True)
                report=now+4
                count=valid=0
                detail=''
            if pending is None or now-sent<.40:
                continue
            c,pending=pending,None
            if c==last and now-sent<3:
                continue
            if any(c) and (not last or not any(last) or now-sent>4):
                lights.start(100)
            lights.rgb(c)
            last,sent=c,time.monotonic()

def main():
    print('Experimental 4-spot bridge | Searching for Govee H8066 on the local network...')
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as sock:
        sock.bind(('',4002))
        ip=ipaddress.IPv4Address(discover(sock))
        if not any(ip in ipaddress.ip_network(n) for n in ('192.168.0.0/16','172.16.0.0/12','10.0.0.0/8')):
            raise ValueError('Use a private LAN address.')
        lights=Lights(sock,str(ip))
        mode=input(f'{ip} | T = test 4 colors then off | B = bridge | Enter = quit: ').strip().lower()
        if mode=='t':
            lights.test()
            mode=input('Type B to start the bridge or Enter to quit: ').strip().lower()
        if mode=='b':
            bridge(lights)

if __name__=='__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('Stopped.')
    except (ValueError,OSError) as e:
        print('Error:',e)
