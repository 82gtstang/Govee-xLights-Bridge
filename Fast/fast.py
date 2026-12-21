import base64, select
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
                if isinstance(msg,dict) and msg.get('cmd')=='scan' and isinstance(msg.get('data'),dict) and msg['data'].get('sku')=='H8066':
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
    if flags & 0xce != 0x40 or dest not in (1,255) or length not in (3,12) or len(b)!=start+length:
        return
    return tuple(b[start:start+length])

# Intervals are sender limits, not measured device response rates.
MODES={'b':(.100,.015),'s':(.200,.045),'p':(.050,0)}

def segment(c,i):
    frame=bytearray(20)
    frame[:4]=bytes.fromhex('33 05 15 01')
    frame[4:7]=bytes(c[i*3:i*3+3])
    frame[12]=1<<i
    for v in frame[:19]:
        frame[19]^=v
    return base64.b64encode(frame).decode('ascii')

class Output:
    def __init__(self,sock,ip,mode):
        self.sock=sock
        self.dest=(ip,4003)
        self.interval,self.gap=MODES[mode]
        self.last=self.latest=None
        self.queue=[]
        self.due=self.next_frame=self.refresh=0
        self.off_at=self.retry=None
        self.power=False
        self.seen=-100
        self.frames=0
        self.force=False

    def command(self,name,**data):
        send(self.sock,self.dest,name,**data)

    def accept(self,c,now):
        if now-self.seen>4:
            self.force=True
        self.latest,self.seen=c,now

    def off(self,now):
        self.command('turn',value=0)
        self.power=False
        self.off_at=None
        self.retry=now+.25
        self.queue.clear()
        self.last=self.latest
        self.refresh=now+3
        self.force=False

    def tick(self,now):
        c=self.latest
        if c is None:
            return
        lit=any(c)
        if lit:
            self.off_at=self.retry=None
        elif not self.power or len(c)==3:
            if self.power or self.force or (self.retry is not None and now>=self.retry):
                if self.retry is not None and not self.force:
                    self.command('turn',value=0)
                    self.retry=None
                else:
                    self.off(now)
            return
        elif self.off_at is None:
            # Keep the controller awake across short dark gaps.
            self.off_at=now+.55
        elif now>=self.off_at:
            self.off(now)
            return

        if now<self.due:
            return
        if self.queue:
            self.command('ptReal',command=[self.queue.pop(0)])
            self.due=now+self.gap
            return
        if now<self.next_frame:
            return
        if lit and (not self.power or self.force):
            self.command('turn',value=1)
            self.power=True
            self.refresh=0
            self.force=False
            self.brightness=True
            self.due=now+.18
            return
        if getattr(self,'brightness',False):
            self.command('brightness',value=100)
            self.brightness=False
            self.due=now+.18
            return
        full=now>=self.refresh or self.last is None or len(c)!=len(self.last)
        if not full and c==self.last:
            return
        if len(c)==3:
            self.command('colorwc',color=dict(zip('rgb',c)),colorTemInKelvin=0)
        else:
            cmds=[segment(c,i) for i in range(4) if full or self.last[3*i:3*i+3]!=c[3*i:3*i+3]]
            if self.gap:
                self.command('ptReal',command=cmds[:1])
                self.queue=cmds[1:]
                self.due=now+self.gap
            else:
                self.command('ptReal',command=cmds)
        if full:
            self.refresh=now+1.0
        self.frames+=1
        self.last=c
        self.next_frame=now+self.interval

def bridge(output):
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as d:
        d.bind(('127.0.0.1',4048))
        d.setblocking(False)
        print('Listening on 127.0.0.1:4048 | Ctrl+C stops | Send black before stopping.',flush=True)
        started=time.monotonic()
        valid=bad=0
        while True:
            if select.select([d],[],[],.003)[0]:
                latest=None
                for _ in range(128):
                    try:
                        b=d.recv(65535)
                    except BlockingIOError:
                        break
                    rgb=decode(b)
                    if rgb is not None:
                        latest=rgb
                        valid+=1
                    else:
                        bad+=1
                if latest is not None:
                    output.accept(latest,time.monotonic())
            now=time.monotonic()
            output.tick(now)
            if now-started>=4:
                print('DDP frames:',valid,'| rejected:',bad,'| color updates/s: %.1f'%(output.frames/(now-started)),
                      '| latest:',output.latest,flush=True)
                started=now
                valid=bad=output.frames=0

def main():
    print('H8066 Fast | Searching for your spotlights...')
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as sock:
        sock.bind(('',4002))
        ip=ipaddress.IPv4Address(discover(sock))
        if not any(ip in ipaddress.ip_network(n) for n in ('192.168.0.0/16','172.16.0.0/12','10.0.0.0/8')):
            raise ValueError('Use a private LAN address.')
        print('Target',ip,'| B = Fast 10 Hz | S = Slower 5 Hz | P = experimental packed 20 Hz')
        choice=input('Select mode [B] or Q to quit: ').strip().lower() or 'b'
        if choice in MODES:
            bridge(Output(sock,str(ip),choice))
if __name__=='__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('Stopped.')
    except (OSError,ValueError) as e:
        print('Error:',e)
