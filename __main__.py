"""A Python Pulumi program"""

from dotenv import load_dotenv
load_dotenv()
import pulumi
import yaml
import pulumi_proxmoxve as proxmoxve

## vmbr0
vmbr0 = proxmoxve.network.NetworkBridge("vmbr0",
    address="192.168.1.66/24",
    autostart=True,
    gateway="192.168.1.1",
    name="vmbr0",
    node_name="home",
    ports=["enp3s0"],
    opts = pulumi.ResourceOptions(protect=True))

## bridges

with open('bridges.yaml', 'r') as file:
    yaml_content = file.read()

bridges_file = yaml.safe_load(yaml_content)
bridge_ids = {}
ipset_ids = {}

for bridge in bridges_file['bridges']:
    pm_bridge = proxmoxve.network.NetworkBridge(bridge['name'],
        name=bridge['name'],
        address=bridge['address'],
        node_name=bridge['node_name'],
        autostart=bridge['autostart'],
        mtu=bridge['mtu'],
        comment=bridge['comment'])
    bridge_ids[bridge['name']] = pm_bridge.id
    pm_ipset = proxmoxve.network.FirewallIPSet(bridge['name'],
        name=bridge['name'],
        node_name=bridge['node_name'],
        cidrs=[
            {
                "name": bridge['address'],
                "comment": bridge['comment'],
            }
        ])
    ipset_ids[bridge['name']] = pm_ipset.id
bridge_ids['vmbr0'] = vmbr0.id
### vlans and IPSets
#
#with open('vlans.yaml', 'r') as file:
#    yaml_content = file.read()
#
#vlans_file = yaml.safe_load(yaml_content)
#vlan_ids = {}
#
#for vlan in vlans_file['vlans']:
#    pm_vlan = proxmoxve.network.NetworkVlan(
#            vlan['name'],
#            name=vlan['name'],
#            node_name=vlan['node_name'],
#            autostart=vlan['autostart'],
#            comment=vlan['comment'],
#            address=vlan['address'],
#            #gateway
#            interface=vlan['interface'],
#            mtu=vlan['mtu'])
    

pulumi.export("bridge_ids", bridge_ids)
#pulumi.export("vlan_ids", vlan_ids)
pulumi.export("ipset_ids", ipset_ids)
