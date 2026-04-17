# SDN Firewall – Orange Problem
### COMPUTER NETWORKS – UE24CS252B

> **SDN-based Access Control System** using Mininet + Ryu OpenFlow Controller  
> Implements a whitelist-based firewall that allows/blocks traffic using OpenFlow flow rules.

---

## Problem Statement

Design and implement an SDN-based firewall that:
- Maintains a **whitelist of authorized hosts**
- Installs **allow/deny OpenFlow flow rules** on the switch
- **Blocks unauthorized access** from non-whitelisted hosts
- **Verifies access control** through ping and iperf tests
- Performs **regression testing** to verify policy consistency

---

## Network Topology

```
        [Ryu Controller]
              |
        OpenFlow (port 6633)
              |
           [s1] ← OVS Switch
          / | \ \
        h1  h2  h3  h4
   (✅ OK)(✅ OK)(❌ Block)(❌ Block)
  10.0.0.1 10.0.0.2 10.0.0.3 10.0.0.4
```

| Host | IP Address | Status |
|------|-----------|--------|
| h1 | 10.0.0.1 | ✅ Whitelisted (Authorized) |
| h2 | 10.0.0.2 | ✅ Whitelisted (Authorized) |
| h3 | 10.0.0.3 | ❌ Blocked (Unauthorized) |
| h4 | 10.0.0.4 | ❌ Blocked (Unauthorized) |

---

## Design Choices & Justification

- **Single switch star topology** – Simulates a real enterprise LAN where all endpoints connect through a central SDN switch
- **IP-based matching** – More realistic than MAC-based; mirrors real firewall policy
- **Priority 10 for DROP rules, Priority 5 for FORWARD rules** – Higher priority rules match first, ensuring blocks always take precedence over forwarding
- **idle_timeout=30 on forward rules** – Prevents stale flow entries; realistic flow table management
- **Ryu with OpenFlow 1.3** – Most widely supported SDN framework with full match-action support

---

## Prerequisites

```bash
# Install Mininet
sudo apt install mininet -y

# Install Python 3.9 (Ryu requires it)
sudo add-apt-repository ppa:deadsnakes/ppa -y
sudo apt install python3.9 python3.9-distutils -y

# Install pip for Python 3.9
curl https://bootstrap.pypa.io/get-pip.py | sudo python3.9

# Install compatible setuptools and Ryu
sudo python3.9 -m pip install setuptools==58.0.0 --force-reinstall
sudo python3.9 -m pip install eventlet==0.30.2
sudo python3.9 -m pip install ryu
```

---

## Setup & Execution

### Step 1 – Start Ryu Controller (Terminal 1)
```bash
cd ~/sdn-firewall
ryu-manager firewall_controller.py --observe-links
```

### Step 2 – Start Mininet Topology (Terminal 2)
```bash
cd ~/sdn-firewall
sudo python3 topology.py
```

---

## Test Scenarios

### Scenario 1 – Allowed Traffic (h1 ↔ h2)
```
mininet> h1 ping -c 4 h2
mininet> h2 ping -c 4 h1
```
**Expected:** 0% packet loss

### Scenario 2 – Blocked Traffic (h3, h4 → whitelisted hosts)
```
mininet> h3 ping -c 4 h1
mininet> h4 ping -c 4 h2
```
**Expected:** 100% packet loss

### Scenario 3 – Flow Table Verification
```
mininet> sh ovs-ofctl dump-flows s1
```
**Expected:** DROP rules for 10.0.0.3 and 10.0.0.4 with priority=10

### Scenario 4 – iperf Bandwidth Test
```
mininet> h1 iperf -s &
mininet> h2 iperf -c 10.0.0.1 -t 10
```
**Expected:** High bandwidth between whitelisted hosts (~30+ Gbits/sec in simulation)

### Scenario 5 – Regression Test (Policy Consistency)
```
mininet> h1 ping -c 2 h2    ← should pass
mininet> h3 ping -c 2 h1    ← should fail
mininet> h1 ping -c 2 h2    ← should still pass (policy unchanged)
```
**Expected:** Same results both times, proving policy consistency

---

## Expected Output

### Ryu Controller Logs
```
Switch 1 connected. Table-miss rule installed.
ALLOWED: 10.0.0.1 -> 10.0.0.2
BLOCKED: 10.0.0.3 -> 10.0.0.1 (not in whitelist)
DROP rule installed for match: OFPMatch({'eth_type': 2048, 'ipv4_src': '10.0.0.3'})
BLOCKED: 10.0.0.4 -> 10.0.0.2 (not in whitelist)
DROP rule installed for match: OFPMatch({'eth_type': 2048, 'ipv4_src': '10.0.0.4'})
```

### Flow Table (ovs-ofctl dump-flows s1)
```
priority=10,ip,nw_src=10.0.0.3 actions=drop
priority=10,ip,nw_src=10.0.0.4 actions=drop
priority=0 actions=CONTROLLER:65535
```

---

## Proof of Execution (Screenshots)

### 1. Mininet Topology Started
![Topology Start](screenshots/01_mininet_topology_start.png)

### 2. Allowed Ping – h1 ↔ h2 (0% packet loss)
![Allowed Ping](screenshots/02_allowed_ping_h1_h2.png)

### 3. Blocked Ping – h3 & h4 (100% packet loss)
![Blocked Ping](screenshots/03_blocked_ping_h3_h4.png)

### 4. Blocked Ping – Full Output
![Blocked Full](screenshots/04_blocked_ping_100_loss.png)

### 5. Flow Table – DROP rules installed
![Flow Table](screenshots/05_flow_table_dump.png)

### 6. iperf – Bandwidth Test (h1 server, h2 client)
![iperf](screenshots/07_iperf_full_bandwidth.png)

### 7. Wireshark Capture on s1-eth1
![Wireshark](screenshots/08_wireshark_capture.png)

### 8. Ryu Controller Logs – ALLOWED & BLOCKED events
![Ryu Logs](screenshots/09_ryu_controller_logs.png)

### 9. Regression Test – Policy Consistency
![Regression](screenshots/10_regression_test.png)

---

## SDN Concepts Demonstrated

| Concept | Implementation |
|---------|---------------|
| Controller-Switch Interaction | Ryu connects to OVS via OpenFlow 1.3 on port 6633 |
| packet_in Event Handling | Controller receives unknown packets, applies whitelist logic |
| Match-Action Flow Rules | Match on `ipv4_src`, Action = `drop` or `output:port` |
| Flow Rule Priority | DROP=10 (high), FORWARD=5 (low), TABLE-MISS=0 |
| Flow Table Management | idle_timeout=30 on forward rules; persistent DROP rules |

---

## Cleanup

```bash
# Exit Mininet
mininet> exit

# Clean up old configs
sudo mn -c
```

---

## References

1. Mininet Overview – https://mininet.org/overview/
2. Mininet Walkthrough – https://mininet.org/walkthrough/
3. Ryu SDN Framework – https://ryu-sdn.org/
4. OpenFlow 1.3 Specification – https://opennetworking.org/wp-content/uploads/2014/10/openflow-spec-v1.3.0.pdf
5. Mininet GitHub – https://github.com/mininet/mininet
6. Ryu Documentation – https://ryu.readthedocs.io/en/latest/
