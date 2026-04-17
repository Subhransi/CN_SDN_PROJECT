from mininet.net import Mininet
from mininet.node import RemoteController, OVSSwitch
from mininet.topo import Topo
from mininet.cli import CLI
from mininet.log import setLogLevel

class FirewallTopo(Topo):
    """
    Custom topology for SDN Firewall project:
    - 1 OpenFlow switch (s1)
    - 4 hosts: h1, h2 (whitelisted), h3, h4 (blocked)
    All hosts connected to s1
    """
    def build(self):
        # Add switch
        s1 = self.addSwitch('s1')

        # Add whitelisted hosts (authorized)
        h1 = self.addHost('h1', ip='10.0.0.1')
        h2 = self.addHost('h2', ip='10.0.0.2')

        # Add blocked hosts (unauthorized)
        h3 = self.addHost('h3', ip='10.0.0.3')
        h4 = self.addHost('h4', ip='10.0.0.4')

        # Connect all hosts to switch
        self.addLink(h1, s1)
        self.addLink(h2, s1)
        self.addLink(h3, s1)
        self.addLink(h4, s1)

def run():
    topo = FirewallTopo()
    net = Mininet(
        topo=topo,
        controller=lambda name: RemoteController(name, ip='127.0.0.1', port=6633),
        switch=OVSSwitch
    )
    net.start()
    print("*** Network started")
    print("*** Whitelisted hosts: h1 (10.0.0.1), h2 (10.0.0.2)")
    print("*** Blocked hosts:     h3 (10.0.0.3), h4 (10.0.0.4)")
    CLI(net)
    net.stop()

if __name__ == '__main__':
    setLogLevel('info')
    run()
