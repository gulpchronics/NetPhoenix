# NetPhoenix – An Automated Self-Healing Network for Fault Detection and Recovery

**Final-Year Major Project | B.Tech Computer Science and Engineering**

NetPhoenix is a virtualized network automation project developed to demonstrate how network failures can be detected and recovered automatically with the help of Python.

The project uses two VyOS routers connected through two separate Ethernet links. OSPF is configured to provide dynamic routing and an alternate path when one of the links fails. Python, along with the Netmiko library, is used to connect to the routers through SSH, monitor interface conditions, detect failures and perform recovery operations.

The complete network is built and tested using EVE-NG and VMware Workstation Pro. The project does not require physical routers or switches.

**Project status:** The virtual network, redundant links, OSPF routing, SSH connectivity, Python-based monitoring, failure detection, automated recovery, event logging and Wireshark packet inspection have been implemented and tested.

---

## 1. Introduction

In a computer network, a link or device failure can interrupt communication between connected systems. In a traditional network, an administrator may need to identify the failed link, access the router and perform the necessary configuration changes manually.

NetPhoenix is an attempt to reduce this manual effort by combining network redundancy with Python-based automation.

The project uses OSPF to maintain routing information between two VyOS routers. Both routers have two separate connections between them. If one connection becomes unavailable, the other connection provides an alternate path for communication.

Python scripts connect to the routers using SSH and Netmiko. They periodically check the interface status and identify whether a monitored interface is UP or DOWN. When a failure is detected, the recovery mechanism performs the required configuration action and verifies the interface status again.

The project also maintains logs of monitoring and recovery activities. Wireshark is used to inspect OSPF packets exchanged between the routers.

## 2. Project Objectives

The main objectives of NetPhoenix are:

- To design and implement a redundant network using virtual routers.
- To configure IPv4 addressing on router interfaces.
- To implement OSPF dynamic routing between routers.
- To provide an alternate network path in case of link failure.
- To configure SSH access for remote router management.
- To establish communication between Windows and the virtual routers through a management network.
- To develop Python scripts for monitoring router interfaces.
- To detect interface failures automatically.
- To generate alerts when an interface goes down.
- To implement automated recovery using Python and Netmiko.
- To verify the interface status after performing recovery.
- To maintain logs of network monitoring and recovery events.
- To capture and inspect OSPF traffic using tcpdump and Wireshark.

## 3. Technologies and Tools Used

| Technology | Purpose |
|---|---|
| EVE-NG Community Edition | Creating and running the virtual network topology |
| VMware Workstation Pro | Hosting the EVE-NG virtual machine |
| VyOS | Router operating system and network configuration |
| IPv4 | Assigning addresses to router interfaces |
| OSPF | Dynamic routing and alternate path selection |
| SSH / OpenSSH | Secure remote access to routers |
| Python 3 | Network monitoring and automation |
| Netmiko | Executing router commands through SSH |
| tcpdump | Capturing OSPF packets |
| Wireshark | Inspecting captured network traffic |
| Visual Studio Code | Writing and editing Python scripts |
| PowerShell | Running scripts and transferring packet captures |
| Git and GitHub | Maintaining project code, screenshots and documentation |

## 4. System and Development Environment

The project was developed on a Windows laptop using VMware Workstation Pro and EVE-NG.

### Hardware configuration

| Component | Configuration |
|---|---|
| Laptop | Acer Nitro 5 |
| Processor | Intel Core i5-13420H |
| RAM | 16 GB |
| Graphics | NVIDIA RTX 4050 |
| Operating System | Windows 11 Home |
| Available storage | Approximately 210 GB at the beginning of development |

### Software configuration

| Software | Version / Configuration |
|---|---|
| VMware Workstation Pro | 17.6.4 |
| EVE-NG Community Edition | 6.2.0-4 |
| VyOS | Rolling release – 17 October 2026 |
| Python | 3.13.3 |
| Netmiko | Installed using pip |
| Wireshark | Installed on Windows |
| Visual Studio Code | Used for Python development |

The EVE-NG virtual machine was configured with 6 GB RAM, 4 virtual CPUs and a 60 GB virtual disk.

## 5. Network Topology and Design

The main network consists of two VyOS routers, R1 and R2. Both routers are connected through two separate Ethernet links.

Instead of relying on a single connection, the topology provides an alternate connection between the routers. This allows communication to continue through the second link if the first link becomes unavailable.

<figure>
  <img src="screenshots/net-topology.png" alt="NetPhoenix network topology" />
</figure>

*Figure 1: Network topology created in EVE-NG.*

### 5.1 Router Connections

The routers are connected as follows:

| Connection | R1 Interface | R2 Interface | Network |
|---|---|---|---|
| Primary Link | eth0 | eth0 | 10.0.12.0/30 |
| Alternate Link | eth1 | eth1 | 10.0.13.0/30 |
| Management | eth2 | eth2 | 192.168.135.0/24 |

The two router-to-router connections are independent of each other. The management interfaces are connected separately through the EVE-NG Cloud0 management network.

### 5.2 IP Addressing Scheme

The following IPv4 addresses were configured on the router interfaces:

| Router | Interface | IP Address | Purpose |
|---|---|---|---|
| R1 | eth0 | 10.0.12.1/30 | Primary router link |
| R2 | eth0 | 10.0.12.2/30 | Primary router link |
| R1 | eth1 | 10.0.13.1/30 | Alternate router link |
| R2 | eth1 | 10.0.13.2/30 | Alternate router link |
| R1 | eth2 | 192.168.135.200/24 | Management access |
| R2 | eth2 | 192.168.135.201/24 | Management access |

Both router-to-router links use a `/30` subnet because each link requires only two usable host addresses.

The management network uses a separate subnet so that the Windows system can communicate with the routers without interfering with the OSPF links.

### 5.3 Purpose of the Management Network

The management network was added to allow Python scripts running on Windows to access the routers.

The management interfaces are connected to the EVE-NG Cloud0 network. This provides a separate path for SSH communication.

The following addresses are used by the Python monitoring scripts:

- R1: `192.168.135.200`
- R2: `192.168.135.201`

This separation makes it possible to manage the routers even while testing failures on the router-to-router links.

## 6. OSPF Configuration and Redundant Routing

OSPF (Open Shortest Path First) was configured on both routers in Area 0.

Both router-to-router networks were included in the OSPF configuration. This allows the routers to exchange routing information through their connected interfaces.

The following commands were used on both routers:

```bash
configure

set protocols ospf area 0 network 10.0.12.0/30
set protocols ospf area 0 network 10.0.13.0/30

commit
save
```

OSPF neighbor information was checked using:

```bash
run show ip ospf neighbor
```

The interface and routing configuration was also checked to confirm that the links were operational.

### Why OSPF was used

OSPF was selected because it supports dynamic routing and can recalculate routes when the network topology changes.

In this project, the two connections between R1 and R2 provide alternate paths. When one link becomes unavailable, OSPF can use the remaining available path.

This reduces the need to manually configure a new route every time a link failure occurs.

### Initial connectivity testing

Before performing failure experiments, connectivity between the routers was tested using ping.

For example, R2 was used to test the R1 interface addresses:

```bash
run ping 10.0.12.1
run ping 10.0.13.1
```

The initial tests confirmed connectivity over both links.

## 7. SSH Configuration and Remote Router Access

SSH was configured on both VyOS routers so that Python could connect to them remotely.

The following commands were used:

```bash
configure

set service ssh port 22

commit
save
```

The SSH connections were tested from Windows using PowerShell:

```powershell
ssh vyos@192.168.135.200
ssh vyos@192.168.135.201
```

After establishing SSH connectivity, the routers could be accessed from Windows without opening their EVE-NG consoles.

This was an important step because the Python scripts use SSH to execute commands and retrieve information from both routers.

## 8. Python and Netmiko Implementation

Python was selected for the automation part of the project. Netmiko was used because it provides a convenient way to establish SSH connections and execute commands on network devices.

The Python scripts were developed in Visual Studio Code.

The implementation was divided into different tasks so that monitoring, failure detection and recovery could be tested separately before running the complete monitoring process.

### 8.1 Establishing SSH Connections Using Netmiko

The first task was to establish Python-based SSH connections to both routers.

The script uses the router management IP addresses and login credentials to create SSH sessions.

The connection process involves:

1. Defining the router connection details.
2. Establishing an SSH connection to R1.
3. Establishing an SSH connection to R2.
4. Executing router commands.
5. Retrieving the command output.
6. Closing the SSH sessions.

The connection was tested by retrieving OSPF neighbor information from both routers.

This confirmed that Python could communicate with the routers and execute commands remotely.

*Figure 2: Python and Netmiko successfully connecting to R1 and R2.*

### 8.2 Router and Interface Monitoring

After testing SSH connectivity, the next task was to monitor the router interfaces.

The script checks the Ethernet interfaces on both routers:

| Router | Interfaces Monitored |
|---|---|
| R1 | eth0, eth1 |
| R2 | eth0, eth1 |

The monitoring process retrieves the interface information from the routers and checks the operational state.

The script identifies whether the interface is UP or DOWN and displays the result in the terminal.

This provides a basic view of the network's condition without requiring the administrator to log in to each router manually.

*Figure 3: Normal interface monitoring when the network links are operational.*

### 8.3 Failure Detection

The next task was to identify when a monitored interface becomes unavailable.

The failure detection script checks the interface status and looks for a DOWN state.

When an interface is detected as DOWN:

- The router and affected interface are identified.
- A failure alert is generated.
- The event is recorded in the log file.
- The failure information is made available to the recovery process.

The interface output parsing was also tested and corrected to recognise the VyOS interface status properly.

During testing, R1 eth0 was manually disabled to simulate a link failure. The Python script successfully identified the DOWN state.

*Figure 4: Python detecting an interface failure and generating an alert.*

### 8.4 Continuous Monitoring

The main monitoring script runs continuously and checks both routers at regular intervals.

The monitoring cycle follows this sequence:

1. Start the NetPhoenix monitoring process.
2. Connect to R1 using SSH.
3. Check the monitored interfaces.
4. Connect to R2 using SSH.
5. Check its monitored interfaces.
6. Identify any failed interfaces.
7. Start recovery when a failure is detected.
8. Record the monitoring results.
9. Wait for the next monitoring interval.
10. Repeat the process until the user stops the script.

A monitoring interval of 10 seconds was used during testing.

This makes it possible to observe changes in interface status while the script is running.

## 9. Automated Recovery Mechanism

The automated recovery mechanism is the main part of the NetPhoenix project.

The purpose of this component is not only to identify a failure but also to perform a corrective action through Python.

For the implementation, a disabled router interface was used to simulate a failure.

### 9.1 Failure Simulation

The primary link was disabled manually on R1 using the VyOS configuration:

```bash
configure

set interfaces ethernet eth0 disable

commit
save
```

After the interface was disabled, the Python monitoring script detected that R1 eth0 was DOWN.

This was used as the starting point for testing the recovery mechanism.

### 9.2 Automated Recovery Process

When the monitoring script detects that R1 eth0 is DOWN, it performs the following steps:

1. Identifies R1 as the affected router.
2. Identifies eth0 as the failed interface.
3. Records the failure event.
4. Establishes an SSH connection to R1 using Netmiko.
5. Enters configuration mode.
6. Removes the disabled configuration from eth0.
7. Commits the configuration.
8. Checks the interface status again.
9. Records the recovery result.

The configuration action used to restore the interface is:

```bash
delete interfaces ethernet eth0 disable
commit
```

The Python script performs the required commands through Netmiko instead of requiring the administrator to enter them manually.

### 9.3 Recovery Verification

After the recovery action, the script checks the interface status again.

If the interface returns to the UP state, the script records that recovery was successful.

This verification is important because executing a configuration command does not automatically guarantee that the network has returned to its expected condition.

The recovery process therefore includes both the configuration action and a status check.

*Figure 5: Automated failure detection and recovery process.*

*Figure 6: Recovery result and interface status verification.*

### 9.4 Role of OSPF During Recovery

There are two separate functions in the project:

- **OSPF:** Maintains routing information and selects an available route when the network topology changes.
- **Python and Netmiko:** Monitor interface conditions, detect predefined failures and perform the configured recovery action.

During a failure, OSPF handles routing over the available path. Python handles the monitoring and recovery operations.

This combination is the main idea behind NetPhoenix.

## 10. Manual Link Failure and Alternate-Path Testing

Before testing the automated recovery function, a manual link-failure experiment was performed.

The purpose was to check whether the network could maintain connectivity when one of the two router links was disabled.

### Test procedure

1. Both router links were configured and checked.
2. Initial connectivity was verified.
3. R1 eth0 was disabled.
4. The interface state was checked.
5. Connectivity through the second link was tested.
6. The original interface was restored.

The alternate connection used the network `10.0.13.0/30`.

The connectivity test was performed from R2:

```bash
run ping 10.0.13.1
```

### Test result

| Test | Result |
|---|---|
| Primary link disabled | Successful |
| Alternate link available | Yes |
| Ping to R1 through alternate link | Successful |
| Packets transmitted | 9 |
| Packets received | 9 |
| Packet loss | 0% |

The test confirmed that communication could continue through the alternate link while the primary link was disabled.

*Figure 7: Manual link failure experiment.*

## 11. Logging and Monitoring Records

Logging was implemented to maintain a record of the monitoring process.

The log file is stored in:

```text
logs/netphoenix.log
```

The script records information such as:

- NetPhoenix startup and shutdown.
- SSH connection attempts.
- Successful router authentication.
- Router and interface details.
- Interface UP and DOWN states.
- Failure alerts.
- Recovery operations.
- Recovery verification.
- Completion of monitoring cycles.

The log entries include timestamps and event levels such as INFO and WARNING.

For example, a normal monitoring cycle records that both routers were checked and that their monitored interfaces were UP.

When a failure occurs, the log records the detected failure and the recovery activity.

This makes it easier to review what happened during an experiment without relying only on the terminal output.

*Figure 8: NetPhoenix log showing monitoring and router connection events.*

## 12. OSPF Packet Capture and Wireshark Analysis

Packet capture was performed to observe the OSPF traffic exchanged between the routers.

The capture was taken directly on R1 using tcpdump.

The following command was used:

```bash
sudo tcpdump -i eth0 -nn -w /config/netphoenix-ospf.pcap 'ip proto 89'
```

Here:

- `tcpdump` is used to capture packets.
- `-i eth0` selects the router interface.
- `-nn` prevents address and port name resolution.
- `-w` saves the captured packets to a file.
- `ip proto 89` filters OSPF traffic.

The capture file was checked on R1 and then transferred to Windows using SCP.

```powershell
scp -O vyos@192.168.135.200:/config/netphoenix-ospf.pcap .
```

The downloaded PCAP file was opened in Wireshark.

### Observations

The capture showed OSPF Hello packets exchanged between the two routers.

The following details were visible:

| Field | Observed Value |
|---|---|
| Source IP | 10.0.12.1 / 10.0.12.2 |
| Destination IP | 224.0.0.5 |
| Protocol | OSPF |
| IP Protocol Number | 89 |
| Packet Information | Hello Packet |

The multicast address `224.0.0.5` is used by OSPF routers to send packets to all OSPF routers on the local network.

Inspecting these packets helped verify that OSPF protocol traffic was being exchanged between the routers.

*Figure 9: OSPF packet capture using tcpdump.*

*Figure 10: OSPF Hello packets inspected in Wireshark.*

## 13. Problems Faced During Implementation

A few problems were encountered while setting up and testing the project.

### 13.1 OSPF Configuration and Neighbor Checks

Initially, OSPF configuration and neighbor information required repeated checking.

The router interfaces, IP addresses, network statements and router IDs were inspected to identify configuration issues.

### 13.2 EVE-NG Console Access

The router consoles did not initially open as expected from the browser.

The EVE-NG console client was installed and configured on Windows. After that, the VyOS router terminals could be accessed through the topology.

### 13.3 Management Network Connectivity

The Cloud0 management connection initially did not provide the expected connectivity.

The management interface addresses and network connection were checked. Connectivity was tested using ping and ARP inspection before SSH was configured.

### 13.4 Netmiko Connection Error

During the initial Python implementation, a connection error occurred because an unsupported parameter was passed to Netmiko.

The connection details were corrected, and the script was tested again. After the correction, both routers could be accessed successfully.

### 13.5 Interface Status Detection

The first version of the failure detection script did not correctly identify the interface state from the VyOS command output.

The output parsing was modified to recognise the interface status. After the correction, the script could identify both UP and DOWN states.

### 13.6 Packet Capture File Transfer

The OSPF capture was initially saved in the router's configuration directory. The file location was checked using Linux commands before transferring it to Windows.

SCP was then used to copy the PCAP file successfully.

## 14. Project Implementation Status

The following table summarises the work completed so far.

| Task | Description | Status |
|---|---|---|
| Virtual lab setup | Installed and configured EVE-NG | Completed |
| Router installation | Installed two VyOS routers | Completed |
| Network topology | Connected routers using two Ethernet links | Completed |
| IP configuration | Assigned IPv4 addresses to router interfaces | Completed |
| OSPF configuration | Configured Area 0 on both routers | Completed |
| Connectivity testing | Tested both router links using ping | Completed |
| Management network | Connected routers through Cloud0 | Completed |
| SSH configuration | Enabled remote SSH access | Completed |
| Netmiko setup | Installed Python and Netmiko | Completed |
| Remote command execution | Retrieved router information through Python | Completed |
| Interface monitoring | Monitored eth0 and eth1 on both routers | Completed |
| Failure detection | Identified DOWN interface states | Completed |
| Failure alerts | Generated alerts for detected failures | Completed |
| Manual failure simulation | Disabled the primary link for testing | Completed |
| Alternate-path testing | Verified communication through the second link | Completed |
| Automated recovery | Restored a disabled interface through Python | Completed |
| Recovery verification | Checked interface state after recovery | Completed |
| Logging | Recorded monitoring and recovery events | Completed |
| Packet capture | Captured OSPF traffic using tcpdump | Completed |
| Wireshark inspection | Opened and inspected the OSPF capture | Completed |

## 15. Repository Structure

The GitHub repository contains the source code, project documentation, screenshots, logs and progress reports.

```text
NetPhoenix/
│
├── README.md
│
├── docs/
│   ├── NetPhoenix_Progress1.pdf
│   └── NetPhoenix_Progress2.pdf
│
├── logs/
│   └── netphoenix.log
│
├── screenshots/
│   ├── net-topology.png
│   │
│   ├── progress-report-1/
│   │
│   ├── progress-report-2/
│   │
│   ├── progress-report-3/
│   │
│   └── progress-report-4/
│       ├── automated_recovery1.jpeg
│       ├── automated_recovery2.jpeg
│       ├── manual_link_failure.jpeg
│       ├── netphoenix_log.jpeg
│       ├── ospf_file_capture.jpeg
│       └── wireshark_ospf_capture.jpeg
│
└── scripts/
    ├── failure_detection.py
    ├── monitor.py
    ├── netphoenix_test.py
    └── netphoenix_monitor.py
```

*Note: The filenames in this structure should match the actual files uploaded to GitHub.*

## 16. Conclusion

NetPhoenix was developed to demonstrate how network redundancy and Python automation can be used together to handle predefined network failures.

The project began with the creation of a virtual network using two VyOS routers and two independent Ethernet links. OSPF was configured to provide dynamic routing, while a separate management network was used for remote access.

After the network configuration was completed, Python and Netmiko were used to establish SSH connections and monitor router interfaces. The failure detection script was tested by disabling a router interface manually. The script successfully detected the DOWN state and generated an alert.

The automated recovery mechanism was then implemented. It connected to the affected router, removed the disabled interface configuration and verified the interface status after recovery.

The alternate-path test also confirmed that communication could continue through the second link when the primary link was disabled.

Finally, OSPF traffic was captured using tcpdump and inspected using Wireshark. Monitoring and recovery activities were also recorded in the project log file.

Through this project, we gained practical experience with router configuration, OSPF, SSH, Python network automation, failure detection, recovery operations and packet analysis.

---

## Project Information

**Project Name:** NetPhoenix – An Automated Self-Healing Network for Fault Detection and Recovery

**Project Type:** Final-Year Major Project (Group Project)

**Domain:** Computer Networks and Network Automation

**Repository:** [GitHub – NetPhoenix](https://github.com/gulpchronics/NetPhoenix)

**Development Environment:** EVE-NG, VyOS, VMware Workstation Pro, Python, Netmiko and Wireshark

*This repository contains the implementation scripts, screenshots, logs and documentation created during the development and testing of NetPhoenix.*
