#!/usr/bin/env python3 
import os
import configparser
from cs import CloudStack
from rich.console import Console
from rich.table import Table, box

def get_config():
    config = configparser.ConfigParser()
    config.read(os.path.expanduser('~/.cloudstack.ini'))
    return config['cloudstack']

def fetch_vms_data():
    """Générateur qui récupère les données et yield les résultats un par un."""
    conf = get_config()
    cs = CloudStack(
        endpoint=conf.get('endpoint'),
        key=conf.get('api_key'),
        secret=conf.get('secret_key')
    )

    public_ips = cs.listPublicIpAddresses(listall=True)
    mapping_public = {}
    if 'publicipaddress' in public_ips:
        for ip in public_ips['publicipaddress']:
            vm_id = ip.get('virtualmachineid')
            if vm_id:
                addr = ip['ipaddress']
                mapping_public.setdefault(vm_id, []).append(addr)

    vms_response = cs.listVirtualMachines(listall=True)
    vms = vms_response.get('virtualmachine', [])

    for vm in vms:
        name = vm.get('name', 'N/A')
        state = vm.get('state', 'Unknown')
        vm_id = vm.get('id')
        
        nics = vm.get('nic', [])
        private_ip = nics[0].get('ipaddress', 'N/A') if nics else "N/A"
        
        pub_ips = mapping_public.get(vm_id, [])
        public_ip_str = ", ".join(pub_ips) if pub_ips else "-"
        
        yield {
            "name": name,
            "private_ip": private_ip,
            "public_ip": public_ip_str,
            "state": state
        }

if __name__ == "__main__":
    console = Console()
    
    table = Table(box=box.MINIMAL)
    
    table.add_column("Name", style="cyan", no_wrap=True)
    table.add_column("Private IP", style="green")
    table.add_column("Public IP", style="yellow")
    table.add_column("State", justify="right")

    for vm_data in fetch_vms_data():
         state_color = "green" if vm_data['state'].lower() == "running" else "red"
                
         table.add_row(
             vm_data['name'],
             vm_data['private_ip'],
             vm_data['public_ip'],
             f"[{state_color}]{vm_data['state']}[/{state_color}]"
          )
            
    console.print(table)
