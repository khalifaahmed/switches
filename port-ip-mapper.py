import re
import csv
from netmiko import ConnectHandler

device = {
    'device_type': 'cisco_ios',
    'host': '10.174.6.253',  
    'username': 'rs',
    'password': 'R$$vvdc@f9m',
}

def natural_sort_key(s):
    return [int(text) if text.isdigit() else text.lower() for text in re.split(r'(\d+)', s)]

def get_end_device_map():
    try:
        with ConnectHandler(**device) as net_connect:
            print(f"[*] Extracting active devices from {device['host']}...\n")
            
            mac_data = net_connect.send_command("show mac address-table")
            arp_data = net_connect.send_command("show ip arp")

            mac_to_ip = {}
            for line in arp_data.splitlines():
                match = re.search(r'(\d+\.\d+\.\d+\.\d+)\s+\S+\s+([0-9a-fA-F\.]{14})', line)
                if match:
                    mac_to_ip[match.group(2).lower()] = match.group(1)

            port_to_macs = {}
            for line in mac_data.splitlines():
                match = re.search(r'([0-9a-fA-F\.]{14}).*\s+(\S+)', line)
                if match:
                    mac, port = match.group(1).lower(), match.group(2)
                    if '/' in port: 
                        port_to_macs.setdefault(port, []).append(mac)

            sorted_ports = sorted(port_to_macs.keys(), key=natural_sort_key)


            output_file = "Port-IP-Mapper-Rose-253.csv"
            with open(output_file, mode='w', newline='') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(['Port', 'IP Address', 'MAC Address'])

                for port in sorted_ports:
                    for mac in port_to_macs[port]:
                        ip = mac_to_ip.get(mac, "No IP (Silent)")

                        line_out = f"{port:<18} | {ip:<16} | {mac}"
                        print(line_out)
                        writer.writerow([port, ip, mac])

            print(f"\n[!] Success: Only active ports were saved to {output_file}")

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    get_end_device_map()



# =======================================================================================================================================================



# from netmiko import ConnectHandler
# import re

# device = {
#     'device_type': 'cisco_ios',
#     'host': '10.174.6.253',  
#     'username': 'rs',
#     'password': 'R$$vvdc@f9m',
# }



# def natural_sort_key(s):
#     """Helper to sort ports like Gi1/0/2 before Gi1/0/10"""
#     return [int(text) if text.isdigit() else text.lower() for text in re.split(r'(\d+)', s)]

# def get_end_device_map():
#     with ConnectHandler(**device) as net_connect:
#         print("Gathering network data (ARP & MAC tables)...")
        
#         # 1. Get Tables
#         arp_data = net_connect.send_command("show ip arp")
#         mac_data = net_connect.send_command("show mac address-table")

#         # 2. Map MAC to IP
#         mac_to_ip = {}
#         for line in arp_data.splitlines():
#             match = re.search(r'(\d+\.\d+\.\d+\.\d+)\s+\S+\s+([0-9a-fA-F\.]{14})', line)
#             if match:
#                 mac_to_ip[match.group(2).lower()] = match.group(1)

#         # 3. Analyze Ports
#         port_to_macs = {}
#         for line in mac_data.splitlines():
#             # Regex adjusted to be more inclusive of port naming conventions
#             match = re.search(r'([0-9a-fA-F\.]{14}).*\s+(\S*\d/\S*\d|\S+\d+)', line)
#             if match:
#                 mac, port = match.group(1).lower(), match.group(2)
#                 if port not in port_to_macs:
#                     port_to_macs[port] = []
#                 port_to_macs[port].append(mac)

#         # 4. Format All Ports (No filtering)
#         final_list = []
#         for port, macs in port_to_macs.items():
#             for mac in macs:
#                 ip = mac_to_ip.get(mac, "No IP (Silent)")
#                 final_list.append({'port': port, 'ip': ip, 'mac': mac})

#         # 5. Sort Ascendingly
#         final_list.sort(key=lambda x: (natural_sort_key(x['port']), x['ip']))

#         # 6. Display Table
#         print(f"\n{'PORT':<18} | {'IP ADDRESS':<16} | {'MAC ADDRESS'}")
#         print("-" * 60)
        
#         current_port = ""
#         for entry in final_list:
#             # Clean up: only print the port name for the first entry of that port
#             display_port = entry['port'] if entry['port'] != current_port else ""
#             print(f"{display_port:<18} | {entry['ip']:<16} | {entry['mac']}")
#             current_port = entry['port']

# if __name__ == "__main__":
#     # Ensure 'device' dictionary is defined before running
#     get_end_device_map()


